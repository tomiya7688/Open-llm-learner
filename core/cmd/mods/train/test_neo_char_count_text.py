import unittest

from neo_char_count_text import char_count_text


class CharCountTextTest(unittest.TestCase):
    # 正常系: 文字数を「N 文字」の形にする

    def test_counts_ascii(self):
        self.assertEqual(char_count_text("abc"), "3 文字")

    def test_counts_japanese(self):
        self.assertEqual(char_count_text("こんにちは"), "5 文字")

    def test_empty_string_is_zero(self):
        self.assertEqual(char_count_text(""), "0 文字")

    def test_counts_spaces(self):
        self.assertEqual(char_count_text("a b"), "3 文字")

    def test_counts_newline_as_character(self):
        self.assertEqual(char_count_text("a\nb"), "3 文字")

    def test_counts_emoji_as_one_codepoint(self):
        self.assertEqual(char_count_text("😀"), "1 文字")

    def test_counts_long_text(self):
        self.assertEqual(char_count_text("x" * 1000), "1000 文字")

    def test_returns_str(self):
        self.assertIsInstance(char_count_text("a"), str)

    # 異常系: 型違いは TypeError

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            char_count_text(None)

    def test_rejects_int(self):
        with self.assertRaises(TypeError):
            char_count_text(10)

    def test_rejects_bytes(self):
        with self.assertRaises(TypeError):
            char_count_text(b"abc")

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            char_count_text(["a"])

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            char_count_text(True)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            char_count_text(1.5)

    def test_rejects_dict(self):
        with self.assertRaises(TypeError):
            char_count_text({"a": 1})

    def test_rejects_tuple(self):
        with self.assertRaises(TypeError):
            char_count_text(("a",))


if __name__ == "__main__":
    unittest.main()
