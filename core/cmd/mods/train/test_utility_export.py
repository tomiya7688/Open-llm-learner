# 補助機能の結果の書き出し（U3307）の単体試験。標準ライブラリの unittest だけを使う。
# {"責務":{"UtilityExportTest":"table_to_csv と table_to_markdown の正常系・エスケープ・改行・拒否の経路を確かめる"},
#  "処理":["正常系の出力を確かめる","引用符・改行・| のエスケープを確かめる","形が合わない入力の拒否を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}

import csv
import io
import unittest

from utility_export import table_to_csv, table_to_markdown


# {"責務":{"UtilityExportTest":"書き出しの関数の振る舞いを検査する"},
#  "処理":["CSV と Markdown の正常系を確かめる","引用符・改行・| の扱いを確かめる","拒否の経路を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
class UtilityExportTest(unittest.TestCase):

    # 列名と行を CSV にし、1 行目が列名で末尾が改行であることを確かめる
    def test_csv_basic(self):
        out = table_to_csv(["話者", "開始"], [["A", "0"], ["B", "3"]])
        self.assertEqual(out, "話者,開始\nA,0\nB,3\n")

    # 行が無い時は列名の行だけになることを確かめる
    def test_csv_header_only(self):
        self.assertEqual(table_to_csv(["a"], []), "a\n")

    # 引用符・カンマ・改行を含むセルが csv の規則で囲まれ、読み戻すと元に戻ることを確かめる
    def test_csv_quotes_and_newlines_round_trip(self):
        cells = ['say "hi"', "a,b", "line1\nline2", "cr\rhere", ""]
        out = table_to_csv(["x", "y"], [[cells[0], cells[1]], [cells[2], cells[3]], [cells[4], "z"]])
        self.assertEqual(out.splitlines(True)[1], '"say ""hi""","a,b"\n')
        back = list(csv.reader(io.StringIO(out)))
        self.assertEqual(back[0], ["x", "y"])
        self.assertEqual(back[1], [cells[0], cells[1]])
        self.assertEqual(back[2], [cells[2], cells[3]])
        self.assertEqual(back[3], [cells[4], "z"])

    # 単一の列の空のセルは csv の規則で "" と書かれ、読み戻すと空の行になることを確かめる
    def test_csv_single_empty_cell(self):
        out = table_to_csv(["only"], [[""]])
        self.assertEqual(out, 'only\n""\n')
        self.assertEqual(list(csv.reader(io.StringIO(out))), [["only"], [""]])

    # None は空文字、整数は十進の文字列になることを確かめる
    def test_csv_none_and_int(self):
        self.assertEqual(table_to_csv(["a", "b"], [[None, 12]]), "a,b\n,12\n")

    # Markdown の見出し・区切り・本文の行を確かめる
    def test_markdown_basic(self):
        out = table_to_markdown(["話者", "本文"], [["A", "こんにちは"]])
        self.assertEqual(out, "| 話者 | 本文 |\n| --- | --- |\n| A | こんにちは |\n")

    # Markdown の本文が無い時は見出しと区切りだけになることを確かめる
    def test_markdown_header_only(self):
        self.assertEqual(table_to_markdown(["a", "b"], []), "| a | b |\n| --- | --- |\n")

    # セルの | が \| になり、表の列の数が崩れないことを確かめる
    def test_markdown_escapes_pipe(self):
        out = table_to_markdown(["a|b"], [["x|y|z"]])
        self.assertEqual(out, "| a\\|b |\n| --- |\n| x\\|y\\|z |\n")

    # セルの改行（LF・CRLF・CR）が空白になり、表が一行ごとに崩れないことを確かめる
    def test_markdown_flattens_newlines(self):
        out = table_to_markdown(["t"], [["1\n2"], ["3\r\n4"], ["5\r6"]])
        self.assertEqual(out, "| t |\n| --- |\n| 1 2 |\n| 3 4 |\n| 5 6 |\n")
        self.assertEqual(len(out.splitlines()), 5)

    # 列名の改行と | も同じ規則で整えられることを確かめる
    def test_markdown_header_escape(self):
        out = table_to_markdown(["a\nb|c"], [])
        self.assertEqual(out, "| a b\\|c |\n| --- |\n")

    # 列名が空・空白だけ・文字列でない時は ValueError になることを確かめる
    def test_reject_bad_columns(self):
        for bad in ([], [""], ["  "], [1], "ab", None):
            with self.subTest(columns=bad):
                with self.assertRaises(ValueError):
                    table_to_csv(bad, [])
                with self.assertRaises(ValueError):
                    table_to_markdown(bad, [])

    # 行の長さが列名と合わない時は ValueError になることを確かめる
    def test_reject_row_length(self):
        with self.assertRaises(ValueError):
            table_to_csv(["a", "b"], [["only one"]])
        with self.assertRaises(ValueError):
            table_to_markdown(["a"], [["x", "y"]])

    # 行が一覧でない（文字列など）時は ValueError になることを確かめる
    def test_reject_row_not_list(self):
        with self.assertRaises(ValueError):
            table_to_csv(["a"], ["xyz"])
        with self.assertRaises(ValueError):
            table_to_markdown(["a"], [None])

    # 行の一覧そのものが一覧でない時は ValueError になることを確かめる
    def test_reject_rows_not_list(self):
        with self.assertRaises(ValueError):
            table_to_csv(["a"], "x")

    # 小数・真偽値・未知の型のセルは ValueError になり、表の表記の違いを持ち込まないことを確かめる
    def test_reject_cell_types(self):
        for bad in (1.5, True, {"k": 1}, [1]):
            with self.subTest(cell=bad):
                with self.assertRaises(ValueError):
                    table_to_csv(["a"], [[bad]])
                with self.assertRaises(ValueError):
                    table_to_markdown(["a"], [[bad]])


if __name__ == "__main__":
    unittest.main()
