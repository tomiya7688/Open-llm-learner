# 利用者の一時停止の印を、idle 窓の判定が外さないことの試験（U1317）。時刻と検知値は引数で固定する。
# {"責務":{"module":"印の由来（利用者・窓）を区別し、窓の判定が利用者の印を外さず、窓の印は従来どおり外れることを確かめる"},
#  "処理":["一時フォルダの印を使い、apply_pause と idle_window_check を直接呼ぶ","窓の時間帯の中（01:00）で、検知値を固定して走行可の判定にする"]}
import os
import tempfile
import unittest

import idle_window as iw

# 夜間（23:00〜06:00）の窓。検知値は固定し、01:00 は窓の中、12:00 は窓の外
NIGHT_REQ = {"enabled": True, "idle_window_start": "23:00", "idle_window_end": "06:00", "idle_seconds": 10**6, "locked": False, "cpu_percent": 0}


class PauseGuardTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダの印のパスを用意する"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.mark = os.path.join(self.tmp.name, "pause.flag")

    # {"責務":{"tearDown":"一時フォルダを消す"}}
    def tearDown(self):
        self.tmp.cleanup()

    # {"責務":{"_check":"窓の判定を 1 回行う（印のパスを足す）"},"引数":{"now":"HH:MM"},"戻り値":{"result":"idle_window_check の結果"}}
    def _check(self, now):
        return iw.idle_window_check(dict(NIGHT_REQ, now=now, pause_file=self.mark))

    # {"責務":{"test_user_mark_survives_window_run":"利用者が立てた印は、窓が走らせてよいと判断した後も残る"}}
    def test_user_mark_survives_window_run(self):
        self.assertEqual(iw.apply_pause(self.mark, False), "created")  # 利用者の停止
        r = self._check("01:00")
        self.assertTrue(r["run"])  # 窓は走らせてよいと判断する
        self.assertEqual(r["pause_action"], "kept")
        self.assertTrue(os.path.exists(self.mark))
        self.assertEqual(iw._mark_origin(self.mark), "user")

    # {"責務":{"test_window_mark_removed_by_window_run":"窓が立てた印は、窓が走らせてよいと判断した時に従来どおり外れる"}}
    def test_window_mark_removed_by_window_run(self):
        r = self._check("12:00")  # 窓の外で窓が印を立てる
        self.assertEqual((r["run"], r["pause_action"]), (False, "created"))
        self.assertEqual(iw._mark_origin(self.mark), "window")
        r = self._check("01:00")  # 窓の中になり、窓の印を外す
        self.assertEqual((r["run"], r["pause_action"]), (True, "removed"))
        self.assertFalse(os.path.exists(self.mark))

    # {"責務":{"test_window_does_not_take_over_user_mark":"窓の判定は利用者の印の由来を書き換えない（窓が立てた停止として扱わない）"}}
    def test_window_does_not_take_over_user_mark(self):
        iw.apply_pause(self.mark, False)  # 利用者の停止
        r = self._check("12:00")  # 窓の外で窓が止める
        self.assertEqual(r["pause_action"], "unchanged")
        self.assertEqual(iw._mark_origin(self.mark), "user")

    # {"責務":{"test_user_pause_over_window_mark_relabels":"窓の印が立っている時に利用者が止めると、印は利用者のものになり、窓の判定では外れない"}}
    def test_user_pause_over_window_mark_relabels(self):
        self._check("12:00")  # 窓の印
        self.assertEqual(iw.apply_pause(self.mark, False), "relabeled")
        self.assertEqual(iw._mark_origin(self.mark), "user")
        r = self._check("01:00")
        self.assertEqual((r["run"], r["pause_action"]), (True, "kept"))
        self.assertTrue(os.path.exists(self.mark))

    # {"責務":{"test_user_resume_removes_any_mark":"利用者の再開は、利用者の印も窓の印も外す（従来どおり）"}}
    def test_user_resume_removes_any_mark(self):
        iw.apply_pause(self.mark, False)
        self.assertEqual(iw.apply_pause(self.mark, True), "removed")
        self.assertFalse(os.path.exists(self.mark))
        self._check("12:00")
        self.assertEqual(iw.apply_pause(self.mark, True), "removed")
        self.assertFalse(os.path.exists(self.mark))

    # {"責務":{"test_old_mark_body_is_user":"由来の書かれていない既存の印（従来の内容）は利用者の印として残す"}}
    def test_old_mark_body_is_user(self):
        with open(self.mark, "wb") as f:
            f.write(b"pause\n")
        self.assertEqual(iw._mark_origin(self.mark), "user")
        r = self._check("01:00")
        self.assertEqual(r["pause_action"], "kept")
        self.assertTrue(os.path.exists(self.mark))

    # {"責務":{"test_unknown_origin_rejected":"印の由来に未知の値を渡すと拒否し、印に触れない"}}
    def test_unknown_origin_rejected(self):
        with self.assertRaises(iw.IdleWindowError):
            iw.apply_pause(self.mark, False, origin="gpu")
        self.assertFalse(os.path.exists(self.mark))


if __name__ == "__main__":
    unittest.main()
