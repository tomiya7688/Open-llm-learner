# tah_report の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"Markdown の表の作成、欠けた値、| と改行の扱い、空の行、不正な入力を試験する"}}
import unittest

from tah_report import markdown_table


class MarkdownTableTest(unittest.TestCase):
    # {"責務":{"MarkdownTableTest":"markdown_table の正常・境界・不正な入力を試験する"}}

    # 正常な例: 見出し・区切り・各行の表になる
    def test_basic_table(self):
        text = markdown_table([{"name": "a", "loss": 1.5}], ["name", "loss"])
        self.assertEqual(
            text,
            "| name | loss |\n| --- | --- |\n| a | 1.5 |",
        )

    # 境界の例: 欠けた値は空欄、rows が空なら見出しと区切りだけになる
    def test_missing_values_and_empty_rows(self):
        text = markdown_table([{"name": "b"}], ["name", "loss"])
        self.assertIn("| b |  |", text)
        empty = markdown_table([], ["name"])
        self.assertEqual(empty, "| name |\n| --- |")

    # 境界の例: セル内の | は \| に、改行は空白に置き換える
    def test_pipe_and_newline_are_escaped(self):
        text = markdown_table([{"name": "x|y\nz"}], ["name"])
        self.assertIn("| x\\|y z |", text)
        self.assertEqual(text.count("\n"), 2)

    # 不正な例: columns が空、または一覧でないと ValueError / TypeError
    def test_empty_or_wrong_columns_raise(self):
        with self.assertRaises(ValueError):
            markdown_table([], [])
        with self.assertRaises(TypeError):
            markdown_table([], "name")

    # 不正な例: rows の要素が辞書でないと TypeError
    def test_non_dict_row_raises_type_error(self):
        with self.assertRaises(TypeError):
            markdown_table(["a"], ["name"])
