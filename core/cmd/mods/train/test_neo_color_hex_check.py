import unittest

from neo_color_hex_check import check_color_hex


class CheckColorHexTest(unittest.TestCase):
    # 正常系: 大文字・小文字・数字だけの色を受け入れることを確認する

    def test_accepts_uppercase_and_lowercase(self):
        self.assertEqual(check_color_hex("#1A2B3C"), {"ok": True, "problems": []})
        self.assertEqual(check_color_hex("#abcdef"), {"ok": True, "problems": []})

    def test_accepts_digits_only(self):
        self.assertEqual(check_color_hex("#012345"), {"ok": True, "problems": []})

    # 境界値: 長さが 6 文字・8 文字・空文字の場合を確認する

    def test_rejects_six_characters(self):
        result = check_color_hex("#12345")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_rejects_eight_characters_with_leading_space(self):
        result = check_color_hex(" #1A2B3C")
        self.assertFalse(result["ok"])
        self.assertIn("長さは 7 文字（#RRGGBB）である必要があります", result["problems"])

    def test_empty_string_reports_problems_without_exception(self):
        result = check_color_hex("")
        self.assertFalse(result["ok"])
        self.assertGreaterEqual(len(result["problems"]), 1)

    # 値エラー: 先頭の # 無し、16 進以外の文字、全角数字を確認する

    def test_rejects_missing_hash(self):
        result = check_color_hex("1A2B3C")
        self.assertFalse(result["ok"])
        self.assertIn("先頭は # である必要があります", result["problems"])

    def test_rejects_non_hex_letter(self):
        result = check_color_hex("#GG0000")
        self.assertFalse(result["ok"])
        self.assertIn("16 進数（0-9, A-F）のみ使えます", result["problems"])

    def test_rejects_fullwidth_digits(self):
        self.assertFalse(check_color_hex("#\uff10\uff10\uff10\uff10\uff10\uff10")["ok"])

    # 型エラー: str 以外（None・数値・bool）は TypeError にすることを確認する

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            check_color_hex(None)
        with self.assertRaises(TypeError):
            check_color_hex(123456)
        with self.assertRaises(TypeError):
            check_color_hex(True)


if __name__ == "__main__":
    unittest.main()
