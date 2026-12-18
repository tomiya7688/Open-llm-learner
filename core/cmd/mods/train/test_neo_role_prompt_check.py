import unittest

from neo_role_prompt_check import neo_role_prompt_check


class NeoRolePromptCheckTest(unittest.TestCase):
    # 正常系: 条件を満たす指示文は ok になる

    def test_accepts_single_line_within_limit(self):
        self.assertEqual(neo_role_prompt_check("丁寧に答える", 20), {"ok": True, "problems": []})

    def test_accepts_length_equal_to_limit(self):
        self.assertTrue(neo_role_prompt_check("abcd", 4)["ok"])

    # 拒否系: 空・改行・長さ超過を problems で返す

    def test_reports_empty(self):
        self.assertEqual(neo_role_prompt_check("", 10), {"ok": False, "problems": ["空"]})

    def test_reports_newline(self):
        result = neo_role_prompt_check("一行目\n二行目", 100)
        self.assertFalse(result["ok"])
        self.assertIn("改行", result["problems"])

    def test_reports_length_over_limit(self):
        result = neo_role_prompt_check("abcde", 4)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["長さの上限"])

    # 例外系: 型違いと上限の範囲外を確認する

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_role_prompt_check(None, 10)
        with self.assertRaises(TypeError):
            neo_role_prompt_check("a", True)
        with self.assertRaises(TypeError):
            neo_role_prompt_check("a", 1.0)

    def test_rejects_limit_below_one(self):
        with self.assertRaises(ValueError):
            neo_role_prompt_check("a", 0)


if __name__ == "__main__":
    unittest.main()
