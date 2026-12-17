import unittest

from neo_newline_normalize_text import newline_normalize_text


class NewlineNormalizeTextTest(unittest.TestCase):
    # 正常系: CRLF と CR が LF に変わることを確認する

    def test_crlf_becomes_lf(self):
        self.assertEqual(newline_normalize_text("a\r\nb"), "a\nb")

    def test_cr_becomes_lf(self):
        self.assertEqual(newline_normalize_text("a\rb"), "a\nb")

    def test_lf_is_kept(self):
        self.assertEqual(newline_normalize_text("a\nb"), "a\nb")

    # 境界値: 連続する改行と空文字を確認する

    def test_consecutive_crlf_are_not_doubled(self):
        self.assertEqual(newline_normalize_text("a\r\n\r\nb"), "a\n\nb")

    def test_mixed_newlines(self):
        self.assertEqual(newline_normalize_text("a\r\nb\rc\nd"), "a\nb\nc\nd")

    def test_empty_string_stays_empty(self):
        self.assertEqual(newline_normalize_text(""), "")

    def test_text_without_newline_is_unchanged(self):
        self.assertEqual(newline_normalize_text("日本語 text"), "日本語 text")

    # 拒否系: str 以外の型を確認する

    def test_rejects_bytes(self):
        with self.assertRaises(TypeError):
            newline_normalize_text(b"a\r\nb")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            newline_normalize_text(None)


if __name__ == "__main__":
    unittest.main()
