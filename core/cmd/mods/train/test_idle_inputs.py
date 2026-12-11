# 夜間監視の入力（画面ロック・CPU 負荷・最終入力）を差し替える試験（U477）。
# 読取り関数は偽の関数で固定する。読取りが取れない時は安全側（停止）になることを確かめる。
# {"責務":{"module":"idle_window_check に渡す読取り関数の差し替えと、取れない時の安全側を確かめる"},
#  "処理":["既定の入力（最終入力）と差し替えの入力を比べる","画面ロックの真・偽・取れない時を確かめる","CPU 負荷の上限と取れない時を確かめる","op の経路で値を渡せることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダの pause_file だけ"}}
import os
import tempfile
import unittest

import idle_window as iw
import trainer

NIGHT = {"idle_enabled": True, "idle_window_start": "23:00", "idle_window_end": "06:00"}


def base(pause_file, **extra):
    # {"責務":{"base":"夜間の時間帯（01:00 は時間帯の内）の要求を作る試験用の補助"},"引数":{"pause_file":"印のパス"},"戻り値":{"req":"要求の辞書"}}
    req = {"enabled": True, "idle_window_start": "23:00", "idle_window_end": "06:00", "now": "01:00", "pause_file": pause_file}
    req.update(extra)
    return req


def raising():
    # {"責務":{"raising":"読取りに失敗する偽の関数（例外を投げる）"}}
    raise RuntimeError("読めません")


class InjectedIdleTest(unittest.TestCase):
    # {"責務":{"InjectedIdleTest":"最終入力の読取り関数の差し替えを確かめる"}}

    def test_injected_idle_reader_is_used_and_seconds_are_not_clamped(self):
        # 差し替えた読取りの秒数（1000 秒）をそのまま使い、閾値（300 秒）以上なので走らせる
        with tempfile.TemporaryDirectory() as tmp:
            r = iw.idle_window_check(base(os.path.join(tmp, "p")), idle_reader=lambda: 1000.0)
        self.assertEqual((r["run"], r["reason"], r["idle_seconds"]), (True, "idle", 1000.0))

    def test_idle_reader_failure_stops_the_run(self):
        # 読取りが例外を投げたら取れなかったものとし、印を立てて止める
        with tempfile.TemporaryDirectory() as tmp:
            mark = os.path.join(tmp, "p")
            r = iw.idle_window_check(base(mark), idle_reader=raising)
            self.assertEqual((r["run"], r["reason"], r["pause_action"]), (False, "no_detection", "created"))
            self.assertTrue(os.path.exists(mark))

    def test_idle_reader_wrong_type_stops_the_run(self):
        # 読取りの値が数でなければ取れなかったものとして止める（例外にはしない）
        r = iw.idle_window_check(base(""), idle_reader=lambda: "abc")
        self.assertEqual((r["run"], r["reason"]), (False, "no_detection"))

    def test_reader_is_not_called_when_idle_seconds_is_given(self):
        # req で idle_seconds を渡した時は、読取り関数を呼ばない
        calls = []
        r = iw.idle_window_check(base("", idle_seconds=500), idle_reader=lambda: calls.append(1) or 0)
        self.assertEqual(calls, [])
        self.assertEqual(r["reason"], "idle")


class LockReaderTest(unittest.TestCase):
    # {"責務":{"LockReaderTest":"画面ロックの読取りの真・偽・取れない時を確かめる"}}

    def test_locked_screen_runs_without_idle_seconds(self):
        # ロック中は入力の閾値を待たずに「使っていない」とし、走らせる
        r = iw.idle_window_check(base(""), idle_reader=lambda: None, lock_reader=lambda: True)
        self.assertEqual((r["run"], r["reason"], r["locked"]), (True, "locked", True))

    def test_unlocked_screen_falls_back_to_idle_check(self):
        # ロックしていなければ、入力の閾値の判定に戻る（閾値未満なら user_active）
        r = iw.idle_window_check(base(""), idle_reader=lambda: 10.0, lock_reader=lambda: False)
        self.assertEqual((r["run"], r["reason"]), (False, "user_active"))

    def test_lock_unreadable_stops_the_run(self):
        # ロックが取れない（None を返す・例外・型違い）時は安全側で止める
        for reader in (lambda: None, raising, lambda: "locked"):
            with self.subTest(reader=reader):
                r = iw.idle_window_check(base(""), idle_reader=lambda: 9999.0, lock_reader=reader)
                self.assertEqual((r["run"], r["reason"]), (False, "no_detection"))

    def test_lock_outside_window_is_still_outside(self):
        # 時間帯の外では、ロック中でも走らせない（時間帯が先に判定される）
        r = iw.idle_window_check(dict(base(""), now="12:00"), lock_reader=lambda: True)
        self.assertEqual(r["reason"], "outside_window")


class CpuReaderTest(unittest.TestCase):
    # {"責務":{"CpuReaderTest":"CPU 負荷の読取りと上限・取れない時の扱いを確かめる"}}

    def test_low_cpu_with_idle_runs(self):
        # 入力が無音で、CPU が上限（既定 20%）未満なら走らせる
        r = iw.idle_window_check(base(""), idle_reader=lambda: 9999.0, cpu_reader=lambda: 5.0)
        self.assertEqual((r["run"], r["reason"], r["cpu_percent"]), (True, "idle", 5.0))

    def test_high_cpu_stops_with_cpu_busy(self):
        # 既定の上限（20%）以上なら、他のプロセスが使っているとして止める
        r = iw.idle_window_check(base(""), idle_reader=lambda: 9999.0, cpu_reader=lambda: 80.0)
        self.assertEqual((r["run"], r["reason"]), (False, "cpu_busy"))

    def test_cpu_limit_is_configurable(self):
        # 上限は idle_cpu_threshold_percent で変えられる（90% なら 80% でも走らせる）
        r = iw.idle_window_check(dict(base(""), idle_cpu_threshold_percent=90),
                                 idle_reader=lambda: 9999.0, cpu_reader=lambda: 80.0)
        self.assertEqual(r["reason"], "idle")

    def test_cpu_unreadable_stops_the_run(self):
        # CPU が取れない（None・例外・範囲外 150）は安全側で止める
        for reader in (lambda: None, raising, lambda: 150.0):
            with self.subTest(reader=reader):
                r = iw.idle_window_check(base(""), idle_reader=lambda: 9999.0, cpu_reader=reader)
                self.assertEqual((r["run"], r["reason"]), (False, "no_detection"))

    def test_user_active_wins_over_cpu(self):
        # 入力の閾値で既に使用中と判定できる時は、CPU が低くても走らせない（user_active が先）
        r = iw.idle_window_check(base(""), idle_reader=lambda: 10.0, cpu_reader=lambda: 1.0)
        self.assertEqual(r["reason"], "user_active")

    def test_bad_cpu_limit_is_refused(self):
        # 上限の設定が 0〜100 の外なら、CPU を使う時に設定の誤りとして拒否する
        with self.assertRaises(iw.IdleWindowError):
            iw.decide(dict(NIGHT, idle_cpu_threshold_percent=200), 60, 9999, cpu_percent=5)

    def test_pause_mark_follows_cpu_decision(self):
        # CPU で止めた時は印を立て、CPU が落ち着いたら印を外す
        with tempfile.TemporaryDirectory() as tmp:
            mark = os.path.join(tmp, "p")
            busy = iw.idle_window_check(base(mark), idle_reader=lambda: 9999.0, cpu_reader=lambda: 90.0)
            self.assertEqual((busy["run"], busy["pause_action"]), (False, "created"))
            calm = iw.idle_window_check(base(mark), idle_reader=lambda: 9999.0, cpu_reader=lambda: 3.0)
            self.assertEqual((calm["run"], calm["pause_action"]), (True, "removed"))


class DefaultsAndOpTest(unittest.TestCase):
    # {"責務":{"DefaultsAndOpTest":"読取り関数を渡さない時の既定の動きと、op の経路を確かめる"}}

    def test_defaults_do_not_read_lock_or_cpu(self):
        # 既定では画面ロック・CPU を読まない（従来の判定のまま）。出力の値は None
        r = iw.idle_window_check(base(""), idle_reader=lambda: 9999.0)
        self.assertEqual((r["run"], r["reason"], r["locked"], r["cpu_percent"]), (True, "idle", None, None))

    def test_decide_keeps_the_old_signature_results(self):
        # 引数を増やしても、従来の呼び方（cfg・時刻・検知値）の結果は変わらない
        self.assertEqual(iw.decide(NIGHT, 60, 1000), {"run": True, "reason": "idle"})
        self.assertEqual(iw.decide(NIGHT, 60, None), {"run": False, "reason": "no_detection"})

    def test_op_accepts_locked_and_cpu_values(self):
        # op では req の locked と cpu_percent を読む（読取り関数は op からは渡せない）
        r = trainer.OPS["idle_window_check"]({"enabled": True, "now": "03:00", "idle_window_start": "23:00",
                                              "idle_window_end": "06:00", "idle_seconds": None, "locked": True})
        self.assertEqual((r["run"], r["reason"]), (True, "locked"))
        r = trainer.OPS["idle_window_check"]({"enabled": True, "now": "03:00", "idle_window_start": "23:00",
                                              "idle_window_end": "06:00", "idle_seconds": 900, "cpu_percent": 90})
        self.assertEqual((r["run"], r["reason"]), (False, "cpu_busy"))

    def test_op_rejects_bad_locked_and_cpu(self):
        # op の locked は真偽値か null、cpu_percent は 0〜100 の数か null だけ許す
        bads = [{"locked": "yes"}, {"cpu_percent": 101}, {"cpu_percent": True}]
        for extra in bads:
            with self.subTest(extra=extra), self.assertRaises(trainer.InputError):
                trainer.OPS["idle_window_check"](dict({"enabled": True, "now": "03:00", "idle_seconds": 900}, **extra))


if __name__ == "__main__":
    unittest.main()
