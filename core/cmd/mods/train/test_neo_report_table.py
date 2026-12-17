# neo_report_table.to_markdown の試験。正常・不正・空の入力を確かめる。ネットワークは使わない。

import unittest

from neo_report_table import to_markdown


# {"責務":{"ToMarkdownTest":"to_markdown の表の作成、エスケープ、不正値の確認を試験する"},
#  "処理":["ヘッダ・区切り・行の並びを確かめる","パイプと改行のエスケープを確かめる","空の行と不正な入力を確かめる"]}
class ToMarkdownTest(unittest.TestCase):

    # {"責務":{"test_normal_table":"通常の行から、ヘッダ・区切り・各行の順で表ができることを確かめる"},
    #  "処理":["2 行と 2 列で to_markdown を呼ぶ","出力の行と内容を確かめる"]}
    def test_normal_table(self):
        rows = [{"name": "a", "score": 1}, {"name": "b", "score": 2}]
        text = to_markdown(rows, ["name", "score"])
        self.assertEqual(text, "| name | score |\n| --- | --- |\n| a | 1 |\n| b | 2 |")

    # {"責務":{"test_column_order_follows_columns":"列の並びが columns の順になることを確かめる"},
    #  "処理":["columns を逆順にして呼ぶ","ヘッダの並びを確かめる"]}
    def test_column_order_follows_columns(self):
        rows = [{"name": "a", "score": 1}]
        text = to_markdown(rows, ["score", "name"])
        self.assertEqual(text.split("\n")[0], "| score | name |")

    # {"責務":{"test_pipe_is_escaped":"値の中の | が \\| になることを確かめる"},
    #  "処理":["値に | を含む行で呼ぶ","セルが \\| になっているか確かめる"]}
    def test_pipe_is_escaped(self):
        text = to_markdown([{"x": "a|b"}], ["x"])
        self.assertEqual(text.split("\n")[2], "| a\\|b |")

    # {"責務":{"test_newline_becomes_space":"値の改行が 1 行に収まるよう空白になることを確かめる"},
    #  "処理":["値に改行を含む行で呼ぶ","行数が 3 のままか確かめる"]}
    def test_newline_becomes_space(self):
        text = to_markdown([{"x": "a\nb"}], ["x"])
        self.assertEqual(len(text.split("\n")), 3)

    # {"責務":{"test_empty_rows_returns_header_only":"rows が空の時、ヘッダと区切りだけを返すことを確かめる"},
    #  "処理":["rows を空の配列にして呼ぶ","ヘッダと区切りの 2 行か確かめる"]}
    def test_empty_rows_returns_header_only(self):
        self.assertEqual(to_markdown([], ["a", "b"]), "| a | b |\n| --- | --- |")

    # {"責務":{"test_empty_columns_raises":"columns が空の時に ValueError になることを確かめる"},
    #  "処理":["columns を空の配列にして呼ぶ","ValueError が出るか確かめる"]}
    def test_empty_columns_raises(self):
        with self.assertRaises(ValueError):
            to_markdown([{"a": 1}], [])

    # {"責務":{"test_missing_key_raises":"行に列のキーが無い時に ValueError になることを確かめる"},
    #  "処理":["列 b の無い行で呼ぶ","ValueError が出るか確かめる"]}
    def test_missing_key_raises(self):
        with self.assertRaises(ValueError):
            to_markdown([{"a": 1}], ["a", "b"])

    # {"責務":{"test_type_errors":"配列でない入力と辞書でない行が TypeError になることを確かめる"},
    #  "処理":["rows に文字列を渡す","columns に文字列を渡す","行に数値を入れて渡す","TypeError が出るか確かめる"]}
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            to_markdown("abc", ["a"])
        with self.assertRaises(TypeError):
            to_markdown([{"a": 1}], "a")
        with self.assertRaises(TypeError):
            to_markdown([1], ["a"])
        with self.assertRaises(TypeError):
            to_markdown([{"a": 1}], [1])


if __name__ == "__main__":
    unittest.main()
