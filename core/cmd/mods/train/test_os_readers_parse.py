# macOS・Windows の画面ロックと CPU の読取り（U610・U611）の試験。固定の出力文字列だけを使い、実コマンドは実行しない。
# 実機の出力での確認は未実施（この環境に macOS・Windows は無い）。
import platform
import unittest
from unittest import mock

import idle_window as iw

IOREG_LOCKED = '''+-o Root  <class IORegistryEntry>
  | {
  |   "CGSSessionScreenIsLocked" = Yes
  |   "kCGSSessionOnConsoleKey" = Yes
  | }
'''
IOREG_UNLOCKED = '  |   "CGSSessionScreenIsLocked" = No\n'
IOREG_NO_KEY = '  |   "kCGSSessionOnConsoleKey" = Yes\n'
TOP = '''Processes: 400 total, 3 running
Load Avg: 1.5, 1.4, 1.3
CPU usage: 12.50% user, 7.50% sys, 80.00% idle
SharedLibs: 300M resident
'''
TASKS_LOCKED = '''Image Name                     PID Session Name
System Idle Process              0 Services
LogonUI.exe                   1234 Console             1     50,000 K
'''
TASKS_OPEN = 'Image Name   PID\nexplorer.exe   100 Console\n'
COUNTER_RAW = "23.456789\r\n"
COUNTER_FULL = "Timestamp : 2026/12/12\nCookedValue : 7,5\nRawValue : 1\n"


class ParseTest(unittest.TestCase):
    def test_macos_locked(self):
        self.assertIs(iw.parse_macos_locked(IOREG_LOCKED), True)
        self.assertIs(iw.parse_macos_locked(IOREG_UNLOCKED), False)

    def test_macos_locked_unknown_is_none(self):
        for t in (IOREG_NO_KEY, "", None, 5, '"CGSSessionScreenIsLocked" = Maybe'):
            self.assertIsNone(iw.parse_macos_locked(t))

    def test_macos_cpu_is_100_minus_idle(self):
        self.assertAlmostEqual(iw.parse_macos_cpu(TOP), 20.0)
        self.assertAlmostEqual(iw.parse_macos_cpu("CPU usage: 1.0% user, 1.0% sys, 100% idle"), 0.0)

    def test_macos_cpu_bad_is_none(self):
        for t in ("", None, "no cpu line", "CPU usage: x% idle"):
            self.assertIsNone(iw.parse_macos_cpu(t))

    def test_windows_locked(self):
        self.assertIs(iw.parse_windows_locked(TASKS_LOCKED), True)
        self.assertIs(iw.parse_windows_locked(TASKS_OPEN), False)
        self.assertIs(iw.parse_windows_locked('"logonui.exe","12"'), True)

    def test_windows_locked_empty_is_none(self):
        for t in ("", "  \n", None, 3):
            self.assertIsNone(iw.parse_windows_locked(t))

    def test_windows_cpu(self):
        self.assertAlmostEqual(iw.parse_windows_cpu(COUNTER_RAW), 23.456789)
        self.assertAlmostEqual(iw.parse_windows_cpu(COUNTER_FULL), 7.5)

    def test_windows_cpu_bad_is_none(self):
        for t in ("", None, "abc", "-3\n", "250\n"):
            self.assertIsNone(iw.parse_windows_cpu(t))


class ReaderTest(unittest.TestCase):
    def test_readers_use_expected_commands(self):
        seen = []

        def run(args):
            seen.append(args[0])
            return {"ioreg": IOREG_LOCKED, "top": TOP, "tasklist": TASKS_LOCKED, "powershell": COUNTER_RAW}[args[0]]
        self.assertIs(iw.read_screen_locked_macos(run=run), True)
        self.assertAlmostEqual(iw.read_cpu_percent_macos(run=run), 20.0)
        self.assertIs(iw.read_screen_locked_windows(run=run), True)
        self.assertAlmostEqual(iw.read_cpu_percent_windows(run=run), 23.456789)
        self.assertEqual(seen, ["ioreg", "top", "tasklist", "powershell"])

    def test_failure_is_none(self):
        def boom(args):
            raise OSError("none")
        for f in (iw.read_screen_locked_macos, iw.read_cpu_percent_macos,
                  iw.read_screen_locked_windows, iw.read_cpu_percent_windows):
            self.assertIsNone(f(run=boom))

    def test_missing_command_is_none(self):
        with mock.patch.object(iw.shutil, "which", return_value=None):
            self.assertIsNone(iw.read_screen_locked_macos())
            self.assertIsNone(iw.read_cpu_percent_windows())

    def test_timeout_is_none(self):
        import subprocess
        with mock.patch.object(iw.shutil, "which", return_value="/x/top"), \
                mock.patch.object(iw.subprocess, "run", side_effect=subprocess.TimeoutExpired("top", 5)):
            self.assertIsNone(iw.read_cpu_percent_macos())


class DispatchTest(unittest.TestCase):
    def test_dispatch_by_platform_system(self):
        with mock.patch.object(platform, "system", return_value="Darwin"), \
                mock.patch.object(iw, "read_screen_locked_macos", return_value=True) as m:
            self.assertIs(iw.read_screen_locked(), True)
            m.assert_called_once()
        with mock.patch.object(platform, "system", return_value="Windows"), \
                mock.patch.object(iw, "read_cpu_percent_windows", return_value=12.0) as m:
            self.assertEqual(iw.read_cpu_percent(), 12.0)
            m.assert_called_once()
        with mock.patch.object(platform, "system", return_value="Darwin"), \
                mock.patch.object(iw, "read_cpu_percent_macos", return_value=3.0):
            self.assertEqual(iw.read_cpu_percent(), 3.0)
        with mock.patch.object(platform, "system", return_value="Windows"), \
                mock.patch.object(iw, "read_screen_locked_windows", return_value=False):
            self.assertIs(iw.read_screen_locked(), False)

    def test_linux_unchanged(self):
        with mock.patch.object(platform, "system", return_value="Linux"):
            self.assertIs(iw.read_screen_locked(env={"XDG_SESSION_ID": "1"}, run=lambda a: "yes\n"), True)
            self.assertIsNone(iw.read_screen_locked(env={}))
            vals = iter(["cpu 10 0 10 80 0 0 0 0", "cpu 20 0 20 160 0 0 0 0"])
            self.assertAlmostEqual(iw.read_cpu_percent(read=lambda: next(vals), sleep=lambda s: None), 20.0)


if __name__ == "__main__":
    unittest.main()
