import unittest

from neo_help_line_text import neo_help_line_text


class NeoHelpLineTextTest(unittest.TestCase):
    # 正常系: フラグ名と説明の整形を確認する

    def test_adds_double_dash_prefix(self):
        self.assertTrue(neo_help_line_text("out", "出力先").startswith("--out"))

    def test_joins_with_two_spaces(self):
        self.assertEqual(neo_help_line_text("out", "出力先"), "--out  出力先")

    def test_long_flag_name(self):
        self.assertEqual(neo_help_line_text("epochs", "学習回数"), "--epochs  学習回数")

    def test_hyphen_in_flag_name(self):
        self.assertEqual(neo_help_line_text("dry-run", "実行しない"), "--dry-run  実行しない")

    def test_single_letter_flag_name(self):
        self.assertEqual(neo_help_line_text("v", "詳細表示"), "--v  詳細表示")

    def test_keeps_description_text_as_is(self):
        self.assertEqual(neo_help_line_text("a", "  余白あり  "), "--a    余白あり  ")

    def test_ascii_description(self):
        self.assertEqual(neo_help_line_text("seed", "random seed"), "--seed  random seed")

    def test_underscore_in_flag_name(self):
        self.assertEqual(neo_help_line_text("max_len", "最大長"), "--max_len  最大長")

    # 拒否系: 型違いと空の入力を確認する

    def test_rejects_int_name(self):
        with self.assertRaises(TypeError):
            neo_help_line_text(1, "説明")

    def test_rejects_none_desc(self):
        with self.assertRaises(TypeError):
            neo_help_line_text("out", None)

    def test_rejects_bytes_name(self):
        with self.assertRaises(TypeError):
            neo_help_line_text(b"out", "説明")

    def test_rejects_empty_name(self):
        with self.assertRaises(ValueError):
            neo_help_line_text("", "説明")

    def test_rejects_empty_desc(self):
        with self.assertRaises(ValueError):
            neo_help_line_text("out", "")

    def test_rejects_whitespace_only_name(self):
        with self.assertRaises(ValueError):
            neo_help_line_text("   ", "説明")

    def test_rejects_whitespace_only_desc(self):
        with self.assertRaises(ValueError):
            neo_help_line_text("out", "\t ")

    def test_rejects_list_desc(self):
        with self.assertRaises(TypeError):
            neo_help_line_text("out", ["説明"])


if __name__ == "__main__":
    unittest.main()
