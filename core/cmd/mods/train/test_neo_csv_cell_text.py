import unittest

from neo_csv_cell_text import neo_csv_cell_text


class CsvCellTextTest(unittest.TestCase):
    # 正常系: 特殊文字が無いセルはそのまま返すことを確認する

    def test_plain_text_is_unchanged(self):
        self.assertEqual(neo_csv_cell_text("abc"), "abc")

    def test_empty_string_is_unchanged(self):
        # 空文字列は引用符を付けずに空のまま返す（境界値）
        self.assertEqual(neo_csv_cell_text(""), "")

    def test_non_ascii_text_is_unchanged(self):
        self.assertEqual(neo_csv_cell_text("東京 タワー"), "東京 タワー")

    # 正常系: 特殊文字を含む時の囲みと引用符の二重化を確認する

    def test_comma_is_quoted(self):
        self.assertEqual(neo_csv_cell_text("a,b"), '"a,b"')

    def test_double_quote_is_doubled_and_quoted(self):
        self.assertEqual(neo_csv_cell_text('say "hi"'), '"say ""hi"""')

    def test_only_a_quote_is_quoted_and_doubled(self):
        # 引用符 1 つだけでも、囲みの 2 つと合わせて 4 つになる（境界値）
        self.assertEqual(neo_csv_cell_text('"'), '""""')

    def test_line_breaks_are_quoted(self):
        self.assertEqual(neo_csv_cell_text("a\nb"), '"a\nb"')
        self.assertEqual(neo_csv_cell_text("a\rb"), '"a\rb"')

    # 拒否系: 型違いを確認する

    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_csv_cell_text(1)
        with self.assertRaises(TypeError):
            neo_csv_cell_text(None)

    def test_bytes_raises_type_error(self):
        # bytes は str ではないので、暗黙に復号せず拒否する
        with self.assertRaises(TypeError):
            neo_csv_cell_text(b"x")


if __name__ == "__main__":
    unittest.main()
