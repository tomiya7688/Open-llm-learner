# 夜間・アイドル時の走行（idle_window.py・U421）の試験。時刻と検知値は引数で固定する。
# {"責務":{"module":"in_window・decide・apply_pause・idle_window_check と trainer の idle_window_check op"}}
import os
import tempfile
import unittest
from unittest import mock

import idle_window as iw
import trainer

NIGHT = {"idle_enabled": True, "idle_window_start": "23:00", "idle_window_end": "06:00"}


def m(h, mi=0):
    # {"責務":{"m":"時分を 0 時からの分にする試験用の補助"},"引数":{"h":"時","mi":"分"},"戻り値":{"minutes":"分"}}
    return h * 60 + mi


class IdleWindowTest(unittest.TestCase):
    # {"責務":{"test_in_window_same_day_and_overnight":"同じ日の時間帯と日またぎの境界（開始は含み、終了は含まない）"}}
    def test_in_window_same_day_and_overnight(self):
        self.assertTrue(iw.in_window(m(9), "09:00", "17:00"))
        self.assertFalse(iw.in_window(m(17), "09:00", "17:00"))
        self.assertTrue(iw.in_window(m(23, 30), "23:00", "06:00"))
        self.assertTrue(iw.in_window(m(5, 59), "23:00", "06:00"))
        self.assertFalse(iw.in_window(m(6), "23:00", "06:00"))
        self.assertFalse(iw.in_window(m(12), "23:00", "06:00"))

    # {"責務":{"test_bad_times_rejected":"時刻の形式と、開始と終了が同じ設定を拒否する"}}
    def test_bad_times_rejected(self):
        for bad in ("24:00", "9:00", "12:60", "", None, 5):
            with self.assertRaises(iw.IdleWindowError, msg=repr(bad)):
                iw.parse_hhmm(bad)
        with self.assertRaises(iw.IdleWindowError):
            iw.in_window(0, "10:00", "10:00")

    # {"責務":{"test_disabled_runs_without_constraint":"既定（無効）では制約なしで走る"}}
    def test_disabled_runs_without_constraint(self):
        self.assertEqual(iw.decide({}, m(12), None), {"run": True, "reason": "disabled"})

    # {"責務":{"test_decide_outside_window_and_active":"時間帯の外、または操作中は走らせない。空いていれば走らせる"}}
    def test_decide_outside_window_and_active(self):
        self.assertEqual(iw.decide(NIGHT, m(12), 9999)["reason"], "outside_window")
        self.assertEqual(iw.decide(NIGHT, m(23, 30), 10), {"run": False, "reason": "user_active"})
        self.assertEqual(iw.decide(NIGHT, m(23, 30), 300), {"run": True, "reason": "idle"})
        self.assertFalse(iw.decide(dict(NIGHT, idle_threshold_seconds=600), m(1), 300)["run"])

    # {"責務":{"test_no_detection_is_safe_side":"検知が取れない時は時間帯の内側でも走らせず、明示の許可と時間帯がある時だけ走らせる"}}
    def test_no_detection_is_safe_side(self):
        self.assertEqual(iw.decide(NIGHT, m(1), None), {"run": False, "reason": "no_detection"})
        allow = dict(NIGHT, idle_allow_without_detection=True)
        self.assertEqual(iw.decide(allow, m(1), None), {"run": True, "reason": "window_only"})
        self.assertFalse(iw.decide(allow, m(12), None)["run"])
        only = {"idle_enabled": True, "idle_allow_without_detection": True}
        self.assertEqual(iw.decide(only, m(1), None)["reason"], "no_detection")

    # {"責務":{"test_decide_rejects_bad_config":"型・片方だけの時間帯・負の値を拒否する"}}
    def test_decide_rejects_bad_config(self):
        bads = [({"idle_enabled": 1}, 0), ({"idle_enabled": True, "idle_window_start": "23:00"}, 0),
                ({"idle_enabled": True, "idle_threshold_seconds": -1}, 100), ({"idle_enabled": True, "idle_threshold_seconds": True}, 100)]
        for cfg, idle in bads:
            with self.assertRaises(iw.IdleWindowError, msg=str(cfg)):
                iw.decide(cfg, 0, idle)
        for idle in (-1, True, "5"):
            with self.assertRaises(iw.IdleWindowError, msg=repr(idle)):
                iw.decide({"idle_enabled": True}, 0, idle)

    # {"責務":{"test_apply_pause_creates_and_removes":"走らせない時は印を作り、走らせる時は外す。同じ状態では何もしない"}}
    def test_apply_pause_creates_and_removes(self):
        with tempfile.TemporaryDirectory() as tmp:
            mark = os.path.join(tmp, "pause")
            self.assertEqual(iw.apply_pause(mark, False), "created")
            self.assertTrue(os.path.exists(mark))
            self.assertEqual(iw.apply_pause(mark, False), "unchanged")
            self.assertEqual(iw.apply_pause(mark, True), "removed")
            self.assertEqual(iw.apply_pause(mark, True), "unchanged")
            with self.assertRaises(iw.IdleWindowError):
                iw.apply_pause("", True)
            with self.assertRaises(iw.IdleWindowError):
                iw.apply_pause(os.path.join(tmp, "no", "dir", "p"), False)

    # {"責務":{"test_read_idle_seconds_unavailable":"xprintidle が無い・失敗する・数でない出力の時は None"}}
    def test_read_idle_seconds_unavailable(self):
        with mock.patch("shutil.which", return_value=None):
            self.assertIsNone(iw.read_idle_seconds())
        with mock.patch("shutil.which", return_value="/x/xprintidle"), \
                mock.patch("subprocess.run", side_effect=OSError("no")):
            self.assertIsNone(iw.read_idle_seconds())
        done = mock.Mock(stdout="abc\n")
        with mock.patch("shutil.which", return_value="/x/xprintidle"), mock.patch("subprocess.run", return_value=done):
            self.assertIsNone(iw.read_idle_seconds())
        done = mock.Mock(stdout="12500\n")
        with mock.patch("shutil.which", return_value="/x/xprintidle"), mock.patch("subprocess.run", return_value=done):
            self.assertEqual(iw.read_idle_seconds(), 12.5)

    # {"責務":{"test_check_pause_cycle_and_disabled_keeps_mark":"op の本体が印を立て・外し、無効の時は手で立てた印に触れない"}}
    def test_check_pause_cycle_and_disabled_keeps_mark(self):
        with tempfile.TemporaryDirectory() as tmp:
            mark = os.path.join(tmp, "pause")
            base = {"enabled": True, "idle_window_start": "23:00", "idle_window_end": "06:00", "pause_file": mark}
            r = iw.idle_window_check(dict(base, now="12:00", idle_seconds=9999))
            self.assertEqual((r["run"], r["pause_action"]), (False, "created"))
            r = iw.idle_window_check(dict(base, now="01:00", idle_seconds=9999))
            self.assertEqual((r["run"], r["pause_action"], r["now"]), (True, "removed", "01:00"))
            open(mark, "w").close()
            r = iw.idle_window_check({"enabled": False, "pause_file": mark, "now": "01:00"})
            self.assertEqual(r["pause_action"], "none")
            self.assertTrue(os.path.exists(mark))
            os.remove(mark)
            with mock.patch.object(iw, "read_idle_seconds", return_value=None):
                r = iw.idle_window_check(dict(base, now="01:00"))
            self.assertEqual((r["reason"], r["pause_action"]), ("no_detection", "created"))

    # {"責務":{"test_op_rejects_empty_and_runs":"op は enabled が無い要求と不正な時刻を拒否し、正しい要求で結果を返す"}}
    def test_op_rejects_empty_and_runs(self):
        self.assertIn("idle_window_check", trainer.OPS)
        for bad in ({}, {"enabled": "yes"}, {"enabled": True, "now": "25:00"}, {"enabled": True, "idle_seconds": -3}):
            with self.assertRaises(trainer.InputError, msg=str(bad)):
                trainer.OPS["idle_window_check"](bad)
        r = trainer.OPS["idle_window_check"]({"enabled": True, "now": "03:00", "idle_seconds": 1000,
                                              "idle_window_start": "23:00", "idle_window_end": "06:00"})
        self.assertTrue(r["run"])


if __name__ == "__main__":
    unittest.main()
