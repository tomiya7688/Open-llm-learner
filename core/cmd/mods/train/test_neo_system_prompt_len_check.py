import unittest

from neo_system_prompt_len_check import neo_system_prompt_len_check


class NeoSystemPromptLenCheckTest(unittest.TestCase):
    # 正常系: 上限以内と上限ちょうどは問題なしを確認する

    def test_within_limit_is_ok(self):
        self.assertEqual(
            neo_system_prompt_len_check("あいう", 5),
            {"ok": True, "problems": []},
        )

    def test_exact_limit_is_ok(self):
        self.assertEqual(
            neo_system_prompt_len_check("abcde", 5),
            {"ok": True, "problems": []},
        )

    # 拒否系: 上限超過と型違いを確認する

    def test_over_limit_reports_problem(self):
        self.assertEqual(
            neo_system_prompt_len_check("abcdef", 5),
            {"ok": False, "problems": ["長すぎる"]},
        )

    def test_rejects_max_len_below_one(self):
        with self.assertRaises(ValueError):
            neo_system_prompt_len_check("abc", 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_system_prompt_len_check(None, 5)
        with self.assertRaises(TypeError):
            neo_system_prompt_len_check("abc", True)
        with self.assertRaises(TypeError):
            neo_system_prompt_len_check("abc", 5.0)


if __name__ == "__main__":
    unittest.main()
