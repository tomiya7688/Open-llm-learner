import unittest

from neo_sha256_format_check import sha256_format_check


class Sha256FormatCheckTest(unittest.TestCase):
    # 正常系: 小文字 64 文字の 16 進数字は ok になることを確認する

    def test_lowercase_hex_is_ok(self):
        self.assertEqual(sha256_format_check("0123456789abcdef" * 4), {"ok": True, "problems": []})

    # 境界値: 長さの前後と空文字列を確認する

    def test_63_characters_is_length_problem(self):
        result = sha256_format_check("a" * 63)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_65_characters_is_length_problem(self):
        result = sha256_format_check("a" * 65)
        self.assertFalse(result["ok"])
        self.assertIn("65", result["problems"][0])

    def test_empty_string_is_length_problem(self):
        result = sha256_format_check("")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 値エラー: 大文字と 16 進数以外の文字を確認する

    def test_uppercase_is_problem(self):
        result = sha256_format_check("A" + "a" * 63)
        self.assertFalse(result["ok"])
        self.assertIn("大文字", result["problems"][0])

    def test_non_hex_characters_are_problem(self):
        # 空白は 16 進数ではないため、長さが揃っていても問題になる
        result = sha256_format_check("g" * 63 + " ")
        self.assertFalse(result["ok"])
        self.assertTrue(any("16 進数" in p for p in result["problems"]))

    def test_several_problems_are_reported_together(self):
        # 長さ違反・大文字・記号が同時にあっても、問題を取りこぼさず全て並べる
        result = sha256_format_check("A-")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 3)

    # 型違い: str 以外で TypeError になることを確認する

    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            sha256_format_check(b"a" * 64)
        with self.assertRaises(TypeError):
            sha256_format_check(None)


if __name__ == "__main__":
    unittest.main()
