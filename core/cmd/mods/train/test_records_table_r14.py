#!/usr/bin/env python3
# 記録の表の試験（利用者の補助機能・第十四陣）: U4107（Markdown）、U4108（CSV）、U4109（列の選択と並べ替え）、U4110（欠損と特殊文字）、U4119（見出しの重複検査）を確かめる。
# {"責務":{"RecordsTableR14Test":"records_table の to_markdown・to_csv・select が、設計の全項目どおりに動くことを確かめる"},
#  "処理":["Markdown の見出し・区切り・データ行を確かめる","CSV の見出し・データ行・引用符を確かめる","列の選択・存在しない列・並べ替え・欠損の位置を確かめる","パイプ・改行・カンマ・引用符・全角の空白で表と CSV が壊れないことを確かめる","列の名前の重複で ValueError になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","通信":"なし"}}
import csv
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import records_table  # noqa: E402

ZENKAKU_SPACE = "　"


def count_md_cells(line):
    # {"責務":{"count_md_cells":"Markdown の一行の欄の数を数える。\\| はパイプとして数えない"},"引数":{"line":"表の一行"},"戻り値":"欄の数（区切りを含む数から一を引いた数）","エラー":"なし"}
    # エスケープされたパイプを先に消してから、区切りの数を数える
    text = line.replace("\\|", "")
    return text.count("|") - 1


class RecordsTableR14Test(unittest.TestCase):
    # {"責務":{"RecordsTableR14Test":"記録の表の試験"},"処理":["U4107〜U4110、U4119 の各項目を個別に確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    # --- U4107 記録の表（Markdown） ---

    def test_markdown_header_divider_and_rows(self):
        # {"責務":{"test_markdown_header_divider_and_rows":"見出し行・区切り行・データ行が正しい順で出ることを確かめる"},"処理":["二件の表を作る","各行を完全一致で比べる"],"引数":[],"戻り値":[],"副作用":{}}
        text = records_table.to_markdown(
            [{"名前": "太郎", "年": "3"}, {"名前": "花子", "年": "4"}],
            ["名前", "年"],
        )
        self.assertEqual(
            text.splitlines(),
            ["| 名前 | 年 |", "| --- | --- |", "| 太郎 | 3 |", "| 花子 | 4 |"],
        )

    def test_markdown_missing_key_and_none_are_empty(self):
        # {"責務":{"test_markdown_missing_key_and_none_are_empty":"キーが無い件と None の値が空欄になることを確かめる"},"処理":["None の値と、キーが無い件を入れる","空欄の行を完全一致で比べる"],"引数":[],"戻り値":[],"副作用":{}}
        text = records_table.to_markdown(
            [{"名前": None, "年": "3"}, {"年": "4"}],
            ["名前", "年"],
        )
        self.assertEqual(
            text.splitlines(),
            ["| 名前 | 年 |", "| --- | --- |", "|  | 3 |", "|  | 4 |"],
        )

    def test_markdown_empty_records_gives_header_only(self):
        # {"責務":{"test_markdown_empty_records_gives_header_only":"件が無い時は見出しと区切りだけになることを確かめる"},"処理":["空のリストで表を作る"],"引数":[],"戻り値":[],"副作用":{}}
        text = records_table.to_markdown([], ["名前", "年"])
        self.assertEqual(text.splitlines(), ["| 名前 | 年 |", "| --- | --- |"])

    def test_markdown_empty_columns_gives_empty_string(self):
        # {"責務":{"test_markdown_empty_columns_gives_empty_string":"列が空の時に例外を出さず空文字になることを確かめる"},"処理":["列が空の表を作る"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(records_table.to_markdown([{"a": 1}], []), "")

    # --- U4108 記録の表（CSV） ---

    def test_csv_header_and_rows(self):
        # {"責務":{"test_csv_header_and_rows":"CSV の見出し行とデータ行が正しく出ることを確かめる"},"処理":["二件の CSV を作る","各行を完全一致で比べる"],"引数":[],"戻り値":[],"副作用":{}}
        text = records_table.to_csv(
            [{"名前": "太郎", "年": 3}, {"名前": "花子", "年": 4}],
            ["名前", "年"],
        )
        self.assertEqual(text.splitlines(), ["名前,年", "太郎,3", "花子,4"])

    def test_csv_missing_and_none_are_empty(self):
        # {"責務":{"test_csv_missing_and_none_are_empty":"CSV で欠損が空欄になることを確かめる"},"処理":["None とキーが無い件を入れる","空欄を完全一致で比べる"],"引数":[],"戻り値":[],"副作用":{}}
        text = records_table.to_csv([{"名前": None, "年": "3"}, {"年": "4"}], ["名前", "年"])
        self.assertEqual(text.splitlines(), ["名前,年", ",3", ",4"])

    def test_csv_empty_records_gives_header_only(self):
        # {"責務":{"test_csv_empty_records_gives_header_only":"件が無い時は見出し行だけになることを確かめる"},"処理":["空のリストで CSV を作る"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(records_table.to_csv([], ["名前", "年"]).splitlines(), ["名前,年"])

    def test_csv_empty_columns_gives_empty_string(self):
        # {"責務":{"test_csv_empty_columns_gives_empty_string":"列が空の時に例外を出さず空文字になることを確かめる"},"処理":["列が空の CSV を作る"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(records_table.to_csv([{"a": 1}], []), "")

    # --- U4109 列の選択と並べ替え ---

    def test_select_keeps_only_given_columns_in_order(self):
        # {"責務":{"test_select_keeps_only_given_columns_in_order":"選んだ列だけを指定の順で持つことを確かめる"},"処理":["列を入れ替えて選ぶ","余分な列が無いことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = records_table.select([{"a": 1, "b": 2, "c": 3}], ["c", "a"])
        self.assertEqual(rows, [{"c": 3, "a": 1}])
        self.assertEqual(list(rows[0].keys()), ["c", "a"])

    def test_select_missing_column_is_none_and_empty_in_table(self):
        # {"責務":{"test_select_missing_column_is_none_and_empty_in_table":"存在しない列が None になり、表では空欄になることを確かめる"},"処理":["存在しない列を選ぶ","値が None であることと、表で空欄になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = records_table.select([{"a": 1}], ["a", "無い列"])
        self.assertEqual(rows, [{"a": 1, "無い列": None}])
        text = records_table.to_markdown(rows, ["a", "無い列"])
        self.assertEqual(text.splitlines()[2], "| 1 |  |")

    def test_select_sorts_ascending_by_sort_key(self):
        # {"責務":{"test_select_sorts_ascending_by_sort_key":"sort_key の値で昇順に並ぶことを確かめる"},"処理":["順不同の三件を並べ替える","名前の順を完全一致で比べる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = records_table.select(
            [{"名": "c", "年": 3}, {"名": "a", "年": 1}, {"名": "b", "年": 2}],
            ["名"],
            sort_key="年",
        )
        self.assertEqual([r["名"] for r in rows], ["a", "b", "c"])

    def test_select_puts_missing_sort_values_last(self):
        # {"責務":{"test_select_puts_missing_sort_values_last":"sort_key の値が欠損の件を最後に置くことを確かめる"},"処理":["キーが無い件と None の件を混ぜる","欠損が最後に来ることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = records_table.select(
            [{"名": "x"}, {"名": "y", "年": None}, {"名": "b", "年": 2}, {"名": "a", "年": 1}],
            ["名"],
            sort_key="年",
        )
        self.assertEqual([r["名"] for r in rows], ["a", "b", "x", "y"])

    def test_select_is_stable_for_equal_values(self):
        # {"責務":{"test_select_is_stable_for_equal_values":"同じ値の件が元の順を保つことを確かめる"},"処理":["同じ値の件を並べ替える","元の順が残ることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = records_table.select(
            [{"名": "first", "年": 1}, {"名": "second", "年": 1}, {"名": "zero", "年": 0}],
            ["名"],
            sort_key="年",
        )
        self.assertEqual([r["名"] for r in rows], ["zero", "first", "second"])

    def test_select_without_sort_key_keeps_order(self):
        # {"責務":{"test_select_without_sort_key_keeps_order":"sort_key が無い時は元の順のままであることを確かめる"},"処理":["sort_key を省いて選ぶ","元の順を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = records_table.select([{"名": "b"}, {"名": "a"}], ["名"])
        self.assertEqual([r["名"] for r in rows], ["b", "a"])

    def test_select_does_not_modify_input(self):
        # {"責務":{"test_select_does_not_modify_input":"入力の辞書を書き換えないことを確かめる"},"処理":["元の件を保存して選ぶ","元の件が変わらないことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        original = [{"年": 2, "名": "b"}, {"年": 1, "名": "a"}]
        records_table.select(original, ["名"], sort_key="年")
        self.assertEqual(original, [{"年": 2, "名": "b"}, {"年": 1, "名": "a"}])

    # --- U4110 欠損と特殊文字 ---

    def test_markdown_escapes_pipe(self):
        # {"責務":{"test_markdown_escapes_pipe":"値のパイプが \\| になり、表の欄が増えないことを確かめる"},"処理":["パイプを含む値の行を作る","行の欄の数を数える"],"引数":[],"戻り値":[],"副作用":{}}
        text = records_table.to_markdown([{"名": "a|b", "年": "3"}], ["名", "年"])
        self.assertEqual(text.splitlines()[2], "| a\\|b | 3 |")
        self.assertEqual(count_md_cells(text.splitlines()[2]), 2)

    def test_markdown_replaces_newlines_with_space(self):
        # {"責務":{"test_markdown_replaces_newlines_with_space":"改行（LF・CRLF・CR）が空白になり、行が増えないことを確かめる"},"処理":["三種類の改行を含む値の表を作る","行数と値を完全一致で比べる"],"引数":[],"戻り値":[],"副作用":{}}
        text = records_table.to_markdown(
            [{"名": "一\n二", "年": "三\r\n四", "他": "五\r六"}],
            ["名", "年", "他"],
        )
        self.assertEqual(len(text.splitlines()), 3)
        self.assertEqual(text.splitlines()[2], "| 一 二 | 三 四 | 五 六 |")

    def test_markdown_keeps_zenkaku_space(self):
        # {"責務":{"test_markdown_keeps_zenkaku_space":"全角の空白が欄の中にそのまま残ることを確かめる"},"処理":["全角の空白を含む値の表を作る","値を完全一致で比べる"],"引数":[],"戻り値":[],"副作用":{}}
        text = records_table.to_markdown([{"名": "山" + ZENKAKU_SPACE + "田", "年": "3"}], ["名", "年"])
        self.assertEqual(text.splitlines()[2], "| 山" + ZENKAKU_SPACE + "田 | 3 |")

    def test_csv_quotes_comma_quote_and_newline(self):
        # {"責務":{"test_csv_quotes_comma_quote_and_newline":"カンマ・引用符・改行を含む値が引用符で囲まれ、引用符が二重になることを確かめる"},"処理":["三種類の特殊文字を入れる","CSV の文字列を完全一致で比べる"],"引数":[],"戻り値":[],"副作用":{}}
        text = records_table.to_csv([{"名": 'a,b', "年": 'say "hi"', "他": "x\ny"}], ["名", "年", "他"])
        self.assertEqual(text, '名,年,他\n"a,b","say ""hi""","x\ny"\n')

    def test_csv_roundtrip_with_special_characters(self):
        # {"責務":{"test_csv_roundtrip_with_special_characters":"特殊文字を含む値が CSV を読み戻すと元の値に戻ることを確かめる"},"処理":["パイプ・改行・カンマ・引用符・全角の空白を入れる","csv.reader で読み戻す","値を完全一致で比べる"],"引数":[],"戻り値":[],"副作用":{}}
        values = {
            "パイプ": "a|b|c",
            "改行": "一行目\n二行目",
            "カンマ": "一,二,三",
            "引用符": '"引用"と"続き"',
            "全角": "山" + ZENKAKU_SPACE + "田" + ZENKAKU_SPACE,
            "改行CR": "x\ry",
        }
        columns = list(values.keys())
        text = records_table.to_csv([values], columns)
        rows = list(csv.reader(io.StringIO(text, newline="")))
        self.assertEqual(rows[0], columns)
        self.assertEqual(rows[1], list(values.values()))
        self.assertEqual(len(rows), 2)

    def test_markdown_special_characters_keep_column_count(self):
        # {"責務":{"test_markdown_special_characters_keep_column_count":"特殊文字を含む件でも、全ての行の欄の数が見出しと同じであることを確かめる"},"処理":["特殊文字を含む件の表を作る","各行の欄の数を数える"],"引数":[],"戻り値":[],"副作用":{}}
        values = {
            "パイプ": "a|b",
            "改行": "一\n二",
            "カンマ": "一,二",
            "引用符": '"引"',
            "全角": "山" + ZENKAKU_SPACE + "田",
        }
        columns = list(values.keys())
        text = records_table.to_markdown([values, {}], columns)
        for line in text.splitlines():
            self.assertEqual(count_md_cells(line), len(columns), line)

    def test_missing_and_none_in_csv_roundtrip_as_empty(self):
        # {"責務":{"test_missing_and_none_in_csv_roundtrip_as_empty":"欠損が CSV で空欄として読み戻されることを確かめる"},"処理":["欠損と None を含む件を書く","読み戻して空文字であることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        text = records_table.to_csv([{"a": None}, {}], ["a", "b"])
        rows = list(csv.reader(io.StringIO(text, newline="")))
        self.assertEqual(rows[1:], [["", ""], ["", ""]])

    # --- U4119 表の見出しの重複検査 ---

    def test_markdown_duplicate_columns_raise(self):
        # {"責務":{"test_markdown_duplicate_columns_raise":"Markdown の表で列の名前が重複すると ValueError になることを確かめる"},"処理":["同じ名前の列を二つ入れる","ValueError を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            records_table.to_markdown([{"名": "a"}], ["名", "名"])

    def test_csv_duplicate_columns_raise(self):
        # {"責務":{"test_csv_duplicate_columns_raise":"CSV でも列の名前が重複すると ValueError になることを確かめる"},"処理":["同じ名前の列を二つ入れる","ValueError を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            records_table.to_csv([{"名": "a"}], ["名", "名"])

    def test_duplicate_columns_raise_even_without_records(self):
        # {"責務":{"test_duplicate_columns_raise_even_without_records":"件が無くても見出しの重複で ValueError になることを確かめる"},"処理":["件が空の表で重複を入れる","ValueError を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            records_table.to_markdown([], ["a", "b", "a"])
        with self.assertRaises(ValueError):
            records_table.to_csv([], ["a", "b", "a"])


if __name__ == "__main__":
    unittest.main()
