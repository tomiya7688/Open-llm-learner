import unittest

from neo_image_prompt_len_check import neo_image_prompt_len_check


class NeoImagePromptLenCheckTest(unittest.TestCase):
    # 正常系: 上限以内と上限ちょうどを確認する

    def test_ok_within_limit(self):
        self.assertEqual(neo_image_prompt_len_check("猫", 10), {"ok": True, "problems": []})
        self.assertEqual(neo_image_prompt_len_check("abcde", 5), {"ok": True, "problems": []})

    # 拒否系: 空・上限超え・範囲外・型違いを確認する

    def test_empty_reports_problem(self):
        self.assertEqual(neo_image_prompt_len_check("", 5), {"ok": False, "problems": ["指示が空"]})
        self.assertEqual(neo_image_prompt_len_check("   ", 5), {"ok": False, "problems": ["指示が空"]})

    def test_too_long_reports_problem(self):
        self.assertEqual(
            neo_image_prompt_len_check("abcdef", 5),
            {"ok": False, "problems": ["指示が長すぎる"]},
        )

    def test_rejects_out_of_range_and_wrong_types(self):
        with self.assertRaises(ValueError):
            neo_image_prompt_len_check("a", 0)
        with self.assertRaises(TypeError):
            neo_image_prompt_len_check(None, 5)
        with self.assertRaises(TypeError):
            neo_image_prompt_len_check("a", True)


if __name__ == "__main__":
    unittest.main()
