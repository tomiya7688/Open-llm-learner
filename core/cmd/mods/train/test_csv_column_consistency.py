# csv_column_consistency の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"CSV の列数の一致、食い違う行の行番号、空の入力、区切り文字の検査を試験する"}}
import unittest

from csv_column_consistency import csv_column_consistency


class CsvColumnConsistencyTest(unittest.TestCase):
    # {"責務":{"CsvColumnConsistencyTest":"csv_column_consistency の正常・壊れた・空の入力を試験する"}}

    # 正常な例: 全行の列数が揃っていれば一致、列数は基準の列数
    def test_consistent_rows_match(self):
        result = csv_column_consistency("a,b,c\n1,2,3\n\"x,y\",5,6\n")
        self.assertEqual(result["判定"], "一致")
        self.assertEqual(result["列数"], 3)
        self.assertEqual(result["行数"], 3)
        self.assertEqual(result["不一致"], [])

    # 壊れた例: 列数の違う行を行番号つきで返す（判定名は不一致）
    def test_short_row_is_reported_with_line_number(self):
        result = csv_column_consistency("a,b,c\n1,2\n3,4,5\n")
        self.assertEqual(result["判定"], "不一致")
        self.assertEqual(result["列数"], 3)
        self.assertEqual(result["不一致"], [{"行": 2, "列数": 2}])

    # 空の入力: 行が無いので判定名は「空」
    def test_empty_input_is_empty_verdict(self):
        result = csv_column_consistency("")
        self.assertEqual(result, {"判定": "空", "列数": None, "行数": 0, "不一致": [], "理由": "行が無い"})

    # 完全に空の行は列として数えず、行数にも入れない
    def test_blank_lines_are_skipped(self):
        result = csv_column_consistency("a,b\n\n1,2\n")
        self.assertEqual(result["判定"], "一致")
        self.assertEqual(result["行数"], 2)

    # 区切り文字の指定が 1 文字でなければ ValueError
    def test_invalid_delimiter_raises(self):
        with self.assertRaises(ValueError):
            csv_column_consistency("a;b", delimiter=";;")


if __name__ == "__main__":
    unittest.main()
