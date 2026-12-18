import unittest

from neo_script_run_confirm_check import neo_script_run_confirm_check


class NeoScriptRunConfirmCheckTest(unittest.TestCase):
    # 正常系: 確認が True なら ok になる

    def test_confirmed_is_ok(self):
        self.assertEqual(
            neo_script_run_confirm_check(True),
            {"ok": True, "problems": []},
        )

    # 拒否系: 確認が False なら問題になる

    def test_not_confirmed_reports_problem(self):
        self.assertEqual(
            neo_script_run_confirm_check(False),
            {"ok": False, "problems": ["実行の確認がない"]},
        )

    # 型違い: bool 以外は TypeError になる（1 や文字列も含む）

    def test_rejects_non_bool(self):
        with self.assertRaises(TypeError):
            neo_script_run_confirm_check(1)
        with self.assertRaises(TypeError):
            neo_script_run_confirm_check("yes")
        with self.assertRaises(TypeError):
            neo_script_run_confirm_check(None)


if __name__ == "__main__":
    unittest.main()
