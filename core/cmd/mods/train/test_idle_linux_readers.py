# Linux の画面ロック・CPU の実読取り（U506）の試験。環境に無い時は、None を返す経路を確かめる（スキップしない）。
# {"責務":{"module":"read_screen_locked・read_cpu_percent の値の解釈と、読めない時の None、既定の接続（os_readers）を確かめる"},
#  "処理":["偽の出力で解釈を確かめる","読めない時の None と、停止（no_detection）を確かめる"],"引数":[],"戻り値":[],"副作用":"なし"}
import subprocess
import unittest

import idle_window as iw


def stat(user, idle):
    # {"責務":{"stat":"偽の /proc/stat の先頭行を作る"},"戻り値":{"text":"文字列"}}
    return f"cpu  {user} 0 0 {idle} 0 0 0 0 0 0\ncpu0 1 2 3\n"


class Readers(unittest.TestCase):
    def test_lock_values(self):
        env = {"XDG_SESSION_ID": "3"}
        self.assertTrue(iw.read_screen_locked(env, run=lambda a: "yes\n"))
        self.assertIs(iw.read_screen_locked(env, run=lambda a: "no\n"), False)
        self.assertIsNone(iw.read_screen_locked(env, run=lambda a: "weird"))

    def test_lock_unreadable_is_none(self):
        self.assertIsNone(iw.read_screen_locked({}, run=lambda a: "yes"))
        self.assertIsNone(iw.read_screen_locked({"XDG_SESSION_ID": "a b;"}, run=lambda a: "yes"))

        def boom(a):
            raise subprocess.TimeoutExpired("x", 1)
        self.assertIsNone(iw.read_screen_locked({"XDG_SESSION_ID": "3"}, run=boom))
        self.assertIsNone(iw.read_screen_locked({"XDG_SESSION_ID": "3"}, run=lambda a: (_ for _ in ()).throw(OSError())))

    def test_lock_real_environment_does_not_raise(self):
        self.assertIn(iw.read_screen_locked({"XDG_SESSION_ID": "nonexistent-session-zz"}), (True, False, None))

    def test_cpu_percent(self):
        seq = iter([stat(100, 900), stat(150, 950)])
        v = iw.read_cpu_percent(read=lambda: next(seq), sleep=lambda s: None)
        self.assertAlmostEqual(v, 50.0)
        seq = iter([stat(100, 900), stat(100, 1000)])
        self.assertAlmostEqual(iw.read_cpu_percent(read=lambda: next(seq), sleep=lambda s: None), 0.0)

    def test_cpu_unreadable_is_none(self):
        self.assertIsNone(iw.read_cpu_percent(read=lambda: None, sleep=lambda s: None))
        self.assertIsNone(iw.read_cpu_percent(read=lambda: "garbage", sleep=lambda s: None))
        self.assertIsNone(iw.read_cpu_percent(read=lambda: stat(1, 1), sleep=lambda s: None))  # 合計が増えない

        def boom():
            raise OSError("x")
        self.assertIsNone(iw.read_cpu_percent(read=boom, sleep=lambda s: None))

    def test_cpu_real_in_range_or_none(self):
        v = iw.read_cpu_percent(interval=0.01)
        self.assertTrue(v is None or 0 <= v <= 100)

    def test_os_readers_default_stops_when_unreadable(self):
        base = {"enabled": True, "now": "12:00", "idle_seconds": 9999, "os_readers": True}
        orig = (iw.read_screen_locked, iw.read_cpu_percent)
        iw.read_screen_locked = lambda: None
        iw.read_cpu_percent = lambda: 1.0
        try:
            r = iw.idle_window_check(base)
            self.assertFalse(r["run"])
            self.assertEqual(r["reason"], "no_detection")
            iw.read_screen_locked = lambda: False
            self.assertTrue(iw.idle_window_check(base)["run"])
            iw.read_cpu_percent = lambda: None
            self.assertEqual(iw.idle_window_check(base)["reason"], "no_detection")
            iw.read_cpu_percent = lambda: 90.0
            self.assertEqual(iw.idle_window_check(base)["reason"], "cpu_busy")
        finally:
            iw.read_screen_locked, iw.read_cpu_percent = orig

    def test_default_without_flag_does_not_read(self):
        r = iw.idle_window_check({"enabled": True, "now": "12:00", "idle_seconds": 9999})
        self.assertTrue(r["run"])
        self.assertIsNone(r["locked"])

    def test_explicit_values_win_over_os_readers(self):
        base = {"enabled": True, "now": "12:00", "idle_seconds": 1, "os_readers": True, "locked": True, "cpu_percent": 5}
        r = iw.idle_window_check(base)
        self.assertEqual(r["reason"], "locked")


if __name__ == "__main__":
    unittest.main()
