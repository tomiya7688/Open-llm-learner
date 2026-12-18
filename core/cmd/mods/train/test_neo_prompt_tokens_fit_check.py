import unittest

from neo_prompt_tokens_fit_check import neo_prompt_tokens_fit_check


class NeoPromptTokensFitCheckTest(unittest.TestCase):
    # 正常系: 文脈長の 0.9 倍以下なら ok になることを確認する

    def test_accepts_at_or_below_90_percent(self):
        self.assertEqual(neo_prompt_tokens_fit_check(900, 1000), {"ok": True, "problems": []})
        self.assertEqual(neo_prompt_tokens_fit_check(0, 1), {"ok": True, "problems": []})

    # 拒否系: 0.9 倍を超えたら problems に載ることを確認する

    def test_reports_over_90_percent(self):
        self.assertEqual(
            neo_prompt_tokens_fit_check(901, 1000),
            {"ok": False, "problems": ["入力が長すぎる"]},
        )

    def test_rejects_invalid_ranges(self):
        with self.assertRaises(ValueError):
            neo_prompt_tokens_fit_check(-1, 1000)
        with self.assertRaises(ValueError):
            neo_prompt_tokens_fit_check(10, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_prompt_tokens_fit_check(True, 10)
        with self.assertRaises(TypeError):
            neo_prompt_tokens_fit_check(5, 10.0)


if __name__ == "__main__":
    unittest.main()
