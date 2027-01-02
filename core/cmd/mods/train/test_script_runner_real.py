import shutil
import unittest

import script_runner_real as sr


# 実際の実行系（ruby・luau）を呼ぶ実行器の試験。実行系が無い環境では、その試験だけを飛ばす。
class RealRunnerTest(unittest.TestCase):
    # 試験の前に、ruby が PATH にあるかを確かめる（無ければ飛ばす）。
    @unittest.skipUnless(shutil.which("ruby"), "ruby が無いので飛ばします")
    def test_ruby_prints_result(self):
        out = sr.SubprocessRunner("ruby", ".rb").run("puts 1 + 2")
        self.assertEqual(out, {"ok": True, "result": "3"})

    @unittest.skipUnless(shutil.which("ruby"), "ruby が無いので飛ばします")
    def test_ruby_error_is_reported_not_raised(self):
        out = sr.SubprocessRunner("ruby", ".rb").run('raise "boom"')
        self.assertFalse(out["ok"])
        self.assertIn("終了コード", out["reason"])

    @unittest.skipUnless(shutil.which("ruby"), "ruby が無いので飛ばします")
    def test_ruby_timeout_is_reported(self):
        out = sr.SubprocessRunner("ruby", ".rb", timeout=1).run("loop { }")
        self.assertEqual(out, {"ok": False, "reason": "時間切れ（1 秒）"})

    def test_missing_command_is_reported(self):
        out = sr.SubprocessRunner("no_such_command_xyz", ".x").run("print(1)")
        self.assertFalse(out["ok"])
        self.assertIn("未検出", out["reason"])

    def test_non_string_source_is_refused(self):
        out = sr.SubprocessRunner("no_such_command_xyz", ".x").run(123)
        self.assertFalse(out["ok"])

    # luau は単体で作るため、PATH か環境変数 LUAU_BIN に無ければ飛ばす。
    @unittest.skipUnless(shutil.which("luau"), "luau が無いので飛ばします")
    def test_luau_prints_result(self):
        out = sr.SubprocessRunner("luau", ".luau").run('print(1 + 2)')
        self.assertEqual(out, {"ok": True, "result": "3"})


if __name__ == "__main__":
    unittest.main()
