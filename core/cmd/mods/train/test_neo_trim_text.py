import unittest

from neo_trim_text import trim_text


class TrimTextTest(unittest.TestCase):
    # 正常系: 末尾の空白の除去と字下げの保持を確認する

    def test_removes_trailing_spaces_per_line(self):
        self.assertEqual(trim_text("a  \nb\t\n"), "a\nb")

    def test_keeps_leading_indentation(self):
        self.assertEqual(trim_text("  a  \n    b"), "  a\n    b")

    def test_keeps_middle_blank_lines(self):
        self.assertEqual(trim_text("a\n\n\nb"), "a\n\n\nb")

    # 境界値: 末尾の空行と改行の統一を確認する

    def test_removes_all_trailing_blank_lines(self):
        self.assertEqual(trim_text("a\n\n  \n\n"), "a")

    def test_converts_crlf_and_cr_to_lf(self):
        self.assertEqual(trim_text("a\r\nb\rc"), "a\nb\nc")

    def test_empty_string_stays_empty(self):
        self.assertEqual(trim_text(""), "")

    def test_only_blank_text_becomes_empty(self):
        self.assertEqual(trim_text(" \n\u3000\n"), "")

    def test_fullwidth_space_at_end_is_removed(self):
        self.assertEqual(trim_text("日本語\u3000"), "日本語")

    # 拒否系: str 以外の型を確認する

    def test_rejects_bytes(self):
        with self.assertRaises(TypeError):
            trim_text(b"a\n")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            trim_text(None)


if __name__ == "__main__":
    unittest.main()
