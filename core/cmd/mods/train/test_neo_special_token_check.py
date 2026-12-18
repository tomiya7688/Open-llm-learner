import unittest

from neo_special_token_check import special_token_check


class SpecialTokenCheckTest(unittest.TestCase):
    # 正常系: 空文字と重複が無い並びは ok になることを確認する

    def test_ok_for_distinct_non_empty_tokens(self):
        self.assertEqual(
            special_token_check(["<s>", "</s>", "<pad>"]),
            {"ok": True, "problems": []},
        )

    def test_ok_for_empty_list(self):
        self.assertEqual(special_token_check([]), {"ok": True, "problems": []})

    # 境界系: 空文字と重複をそれぞれ問題として返すことを確認する

    def test_empty_string_is_reported(self):
        result = special_token_check(["<s>", ""])
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["空文字の特殊記号がある"])

    def test_duplicate_is_reported(self):
        result = special_token_check(["<s>", "<s>"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["特殊記号が重複している"])

    def test_both_problems_are_reported(self):
        result = special_token_check(["", ""])
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["problems"],
            ["空文字の特殊記号がある", "特殊記号が重複している"],
        )

    # 型エラーの確認

    def test_rejects_non_list(self):
        with self.assertRaises(TypeError):
            special_token_check("<s>")
        with self.assertRaises(TypeError):
            special_token_check(None)

    def test_rejects_non_str_element(self):
        with self.assertRaises(TypeError):
            special_token_check(["<s>", 1])
        with self.assertRaises(TypeError):
            special_token_check([True])


if __name__ == "__main__":
    unittest.main()
