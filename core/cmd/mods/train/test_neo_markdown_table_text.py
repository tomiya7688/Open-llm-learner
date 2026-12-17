import unittest

from neo_markdown_table_text import neo_markdown_table_text


class MarkdownTableTextTest(unittest.TestCase):
    # 正常系: 基本の表と行 0 件の表を確認する

    def test_basic_table(self):
        got = neo_markdown_table_text(["名前", "数"], [["a", "1"], ["b", "2"]])
        self.assertEqual(got, "| 名前 | 数 |\n| --- | --- |\n| a | 1 |\n| b | 2 |")

    def test_header_only_when_no_rows(self):
        # 行が 0 件でも見出しと区切り行だけで表になる（境界値）
        self.assertEqual(neo_markdown_table_text(["x"], []), "| x |\n| --- |")

    # 正常系: セルの整形（パイプと改行）を確認する

    def test_pipe_in_cell_is_escaped(self):
        got = neo_markdown_table_text(["c"], [["a|b"]])
        self.assertEqual(got, "| c |\n| --- |\n| a\\|b |")

    def test_newline_in_cell_becomes_space(self):
        got = neo_markdown_table_text(["c"], [["x\ny"]])
        self.assertEqual(got, "| c |\n| --- |\n| x y |")

    def test_pipe_in_header_is_escaped(self):
        got = neo_markdown_table_text(["a|b"], [])
        self.assertEqual(got, "| a\\|b |\n| --- |")

    def test_empty_cell_is_allowed(self):
        # 空のセルは表の列数を保ったまま出す
        got = neo_markdown_table_text(["a", "b"], [["", ""]])
        self.assertEqual(got, "| a | b |\n| --- | --- |\n|  |  |")

    # 拒否系: 列数と空の見出しを確認する

    def test_column_mismatch_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_markdown_table_text(["a", "b"], [["1"]])
        with self.assertRaises(ValueError):
            neo_markdown_table_text(["a"], [["1", "2"]])

    def test_empty_headers_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_markdown_table_text([], [])

    # 拒否系: 型違いを確認する

    def test_wrong_outer_types_raise_type_error(self):
        # 文字列は list ではないので、1 文字ずつ列として扱わずに拒否する
        with self.assertRaises(TypeError):
            neo_markdown_table_text("ab", [])
        with self.assertRaises(TypeError):
            neo_markdown_table_text([1], [])

    def test_wrong_row_or_cell_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_markdown_table_text(["a"], ["x"])
        with self.assertRaises(TypeError):
            neo_markdown_table_text(["a"], [["1", 2]])


if __name__ == "__main__":
    unittest.main()
