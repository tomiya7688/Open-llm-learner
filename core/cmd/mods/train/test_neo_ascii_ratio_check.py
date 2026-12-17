import unittest

from neo_ascii_ratio_check import ascii_ratio_check


class AsciiRatioCheckTest(unittest.TestCase):
    # 正常系: ASCII が半分以上の文字列は ok になることを確認する

    def test_all_ascii(self):
        self.assertEqual(ascii_ratio_check("abc"), {"ok": True, "problems": []})

    def test_digits_only(self):
        self.assertEqual(ascii_ratio_check("123"), {"ok": True, "problems": []})

    def test_sentence_with_punctuation(self):
        self.assertEqual(ascii_ratio_check("Hello, world"), {"ok": True, "problems": []})

    def test_exactly_half_is_ok(self):
        self.assertEqual(ascii_ratio_check("ab日本"), {"ok": True, "problems": []})

    def test_mostly_ascii_is_ok(self):
        self.assertEqual(ascii_ratio_check("abc日"), {"ok": True, "problems": []})

    def test_control_and_del_are_ascii(self):
        self.assertEqual(ascii_ratio_check("\x00\x7f"), {"ok": True, "problems": []})

    def test_newline_counts_as_ascii(self):
        self.assertEqual(ascii_ratio_check("ab\n"), {"ok": True, "problems": []})

    def test_spaces_count_as_ascii(self):
        self.assertEqual(ascii_ratio_check("a b c"), {"ok": True, "problems": []})

    # 異常系: ASCII が少ない文字列・空文字・型違いを確認する

    def test_all_japanese_is_not_ok(self):
        self.assertEqual(
            ascii_ratio_check("日本語"),
            {"ok": False, "problems": ["ASCII が少ない"]},
        )

    def test_single_non_ascii_is_not_ok(self):
        self.assertEqual(
            ascii_ratio_check("あ"),
            {"ok": False, "problems": ["ASCII が少ない"]},
        )

    def test_one_ascii_of_three_is_not_ok(self):
        self.assertEqual(
            ascii_ratio_check("a日本"),
            {"ok": False, "problems": ["ASCII が少ない"]},
        )

    def test_mostly_non_ascii_is_not_ok(self):
        self.assertEqual(
            ascii_ratio_check("漢字テスト"),
            {"ok": False, "problems": ["ASCII が少ない"]},
        )

    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            ascii_ratio_check("")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            ascii_ratio_check(None)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            ascii_ratio_check(b"abc")

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            ascii_ratio_check(65)


if __name__ == "__main__":
    unittest.main()
