# OS 別の最終入力の読取り（U512）の試験。実際の Windows・macOS は使えないため、読取りの呼出しは関数の差し替えで模擬する。
import unittest

import idle_window as iw

IOREG = '    | |   "HIDIdleTime" = 5000000000\n'


class TestIdleOsReaders(unittest.TestCase):
    def test_windows_uses_win_reader(self):
        self.assertEqual(iw.read_idle_seconds_os(system="Windows", win_reader=lambda: 12.5), 12.5)

    def test_windows_failure_is_none(self):
        def boom():
            raise OSError("x")
        self.assertIsNone(iw.read_idle_seconds_os(system="Windows", win_reader=boom))

    def test_windows_bad_values_are_none(self):
        for v in (-1, "5", None, True):
            self.assertIsNone(iw.read_idle_seconds_os(system="Windows", win_reader=lambda v=v: v))

    def test_macos_parses_ioreg_nanoseconds(self):
        seen = []
        out = iw.read_idle_seconds_os(system="Darwin", run=lambda a: (seen.append(a), IOREG)[1])
        self.assertEqual(out, 5.0)
        self.assertEqual(seen[0][0], "ioreg")

    def test_macos_unparsable_or_missing_command(self):
        self.assertIsNone(iw.read_idle_seconds_os(system="Darwin", run=lambda a: "nothing"))
        def missing(a):
            raise OSError("none")
        self.assertIsNone(iw.read_idle_seconds_os(system="Darwin", run=missing))

    def test_wayland_reads_gnome_idle_monitor(self):
        env = {"WAYLAND_DISPLAY": "wayland-0"}
        out = iw.read_idle_seconds_os(system="Linux", env=env, run=lambda a: "(uint64 7500,)\n")
        self.assertEqual(out, 7.5)

    def test_wayland_failure_is_none(self):
        def boom(a):
            raise OSError("no gdbus")
        self.assertIsNone(iw.read_idle_seconds_os(system="Linux", env={"WAYLAND_DISPLAY": "w"}, run=boom))

    def test_x11_session_uses_linux_reader(self):
        env = {"WAYLAND_DISPLAY": "w", "DISPLAY": ":0"}  # XWayland 併用は X11 の読取り
        self.assertEqual(iw.read_idle_seconds_os(system="Linux", env=env, linux_reader=lambda: 3), 3.0)

    def test_unknown_os_is_none(self):
        self.assertIsNone(iw.read_idle_seconds_os(system="Plan9"))

    def test_os_readers_flag_uses_os_reader_through_check(self):
        calls = []
        orig = iw.read_idle_seconds_os
        iw.read_idle_seconds_os = lambda: (calls.append(1), 999.0)[1]
        try:
            out = iw.idle_window_check({"enabled": True, "now": "12:00", "os_readers": True, "locked": False, "cpu_percent": 1})
        finally:
            iw.read_idle_seconds_os = orig
        self.assertEqual(calls, [1])
        self.assertTrue(out["run"])

    def test_default_does_not_use_os_reader(self):
        orig = iw.read_idle_seconds_os
        iw.read_idle_seconds_os = lambda: self.fail("既定では呼ばない")
        try:
            iw.idle_window_check({"enabled": True, "now": "12:00"}, idle_reader=lambda: 1000)
        finally:
            iw.read_idle_seconds_os = orig


if __name__ == "__main__":
    unittest.main()
