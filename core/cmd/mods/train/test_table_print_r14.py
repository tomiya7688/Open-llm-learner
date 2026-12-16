#!/usr/bin/env python3
# 印刷用の表の試験（第十四陣）: U4133（表だけの HTML）、U4135（日付の列の統一）、U4137（行数の上限で表を分ける）を確かめる。
# {"責務":{"TablePrintR14Test":"table_print の to_print_html・normalize_date・normalize_date_column・split_markdown_tables が、設計の全項目どおりに動くことを確かめる"},
#  "処理":["HTML の記号の逃がし・欠損の空欄・表だけの形を確かめる","和暦・西暦・直せない値・欠損の日付を確かめる","行数の上限ちょうど・上限超え・0 以下・見出しの一致を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","通信":"なし"}}
import datetime
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import table_print  # noqa: E402


class TablePrintR14Test(unittest.TestCase):
    # {"責務":{"TablePrintR14Test":"印刷用の表の試験"},"処理":["U4133、U4135、U4137 の各項目を個別に確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    # --- U4133 表だけの HTML ---

    # 表だけの HTML になり、<table> で始まり </table> で終わることを確かめる
    def test_html_is_table_only(self):
        out = table_print.to_print_html([{"名": "田中"}], ["名"])
        self.assertTrue(out.startswith("<table>\n"))
        self.assertTrue(out.endswith("</table>\n"))
        self.assertNotIn("<html", out)
        self.assertNotIn("<body", out)

    # HTML の記号（& < > "）が実体参照に逃げることを確かめる
    def test_html_escapes_special_characters(self):
        out = table_print.to_print_html([{"a": '<b>&"x"'}], ["a"])
        self.assertIn("<td>&lt;b&gt;&amp;&quot;x&quot;</td>", out)
        self.assertNotIn("<b>", out)

    # & を二重に逃がさないことを確かめる（既に &amp; と書かれた値も &amp;amp; になる）
    def test_html_does_not_double_escape_ampersand_once(self):
        out = table_print.to_print_html([{"a": "A&B"}], ["a"])
        self.assertIn("<td>A&amp;B</td>", out)

    # 見出しの列の名前も記号が逃げることを確かめる
    def test_html_escapes_header(self):
        out = table_print.to_print_html([], ["<列>"])
        self.assertIn("<th>&lt;列&gt;</th>", out)

    # 欠損（キーが無い・None）は空欄の td になることを確かめる
    def test_html_missing_and_none_are_blank(self):
        out = table_print.to_print_html([{"a": None}, {}], ["a"])
        self.assertEqual(out.count("<td></td>"), 2)
        self.assertNotIn("None", out)

    # 件数が 0 の時は見出しだけの表になり、列が空なら空文字になることを確かめる
    def test_html_empty_records_and_empty_columns(self):
        out = table_print.to_print_html([], ["a"])
        self.assertIn("<tbody>\n</tbody>", out)
        self.assertNotIn("<td>", out)
        self.assertEqual(table_print.to_print_html([{"a": 1}], []), "")

    # 列の名前が重複していると ValueError になることを確かめる
    def test_html_duplicate_columns_rejected(self):
        with self.assertRaises(ValueError):
            table_print.to_print_html([], ["a", "a"])

    # --- U4135 日付の表記 ---

    # 西暦の表記（ハイフン・斜線・ドット・年月日）が YYYY-MM-DD になることを確かめる
    def test_seireki_forms_become_iso(self):
        self.assertEqual(table_print.normalize_date("2026-1-5"), "2026-01-05")
        self.assertEqual(table_print.normalize_date("2026/12/14"), "2026-12-14")
        self.assertEqual(table_print.normalize_date("2026.3.9"), "2026-03-09")
        self.assertEqual(table_print.normalize_date("2026年12月14日"), "2026-12-14")

    # 全角の数字と前後の空白が直ることを確かめる
    def test_fullwidth_and_spaces_are_normalized(self):
        self.assertEqual(table_print.normalize_date("　２０２６－１２－１４ "), "2026-12-14")

    # 令和・平成の和暦が西暦に直ることを確かめる（元年を含む）
    def test_wareki_converted(self):
        self.assertEqual(table_print.normalize_date("令和8年12月14日"), "2026-12-14")
        self.assertEqual(table_print.normalize_date("令和元年5月1日"), "2019-05-01")
        self.assertEqual(table_print.normalize_date("平成31年4月30日"), "2019-04-30")

    # 和暦の境界（元号の切り替わりの前日と当日）を確かめる
    def test_wareki_boundary_at_era_change(self):
        # 平成は 2019 年 4 月 30 日まで。5 月 1 日は令和の期間なので平成としては空欄
        self.assertEqual(table_print.normalize_date("平成31年5月1日"), "")
        # 昭和 64 年 1 月 7 日は昭和の最後の日、1 月 8 日は平成の始まりなので昭和としては空欄
        self.assertEqual(table_print.normalize_date("昭和64年1月7日"), "1989-01-07")
        self.assertEqual(table_print.normalize_date("昭和64年1月8日"), "")

    # 明治の開始日（1868 年 10 月 23 日）と、その前日の境界を確かめる
    def test_meiji_start_boundary(self):
        self.assertEqual(table_print.normalize_date("明治元年10月23日"), "1868-10-23")
        self.assertEqual(table_print.normalize_date("明治元年1月1日"), "")

    # 直せない値（存在しない日付・未来・形が違う・数値）は空欄になることを確かめる
    def test_unconvertible_values_are_blank(self):
        self.assertEqual(table_print.normalize_date("2026-02-30"), "")
        self.assertEqual(table_print.normalize_date("令和9年1月1日"), "")
        self.assertEqual(table_print.normalize_date("去年の暮れ"), "")
        self.assertEqual(table_print.normalize_date("R8.12.14"), "")
        self.assertEqual(table_print.normalize_date(20261214), "")

    # 欠損と空の文字列は空欄になることを確かめる
    def test_missing_values_are_blank(self):
        self.assertEqual(table_print.normalize_date(None), "")
        self.assertEqual(table_print.normalize_date(""), "")
        self.assertEqual(table_print.normalize_date("   "), "")

    # date と datetime の値は YYYY-MM-DD になることを確かめる
    def test_date_objects(self):
        self.assertEqual(table_print.normalize_date(datetime.date(2026, 4, 1)), "2026-04-01")
        self.assertEqual(table_print.normalize_date(datetime.datetime(2026, 4, 1, 9, 30)), "2026-04-01")

    # 列の直しが元の一覧を変えず、件数と順序を保つことを確かめる
    def test_normalize_column_keeps_original_and_order(self):
        records = [{"日付": "令和8年12月14日", "名": "a"}, {"名": "b"}]
        out = table_print.normalize_date_column(records, "日付")
        self.assertEqual(out, [{"日付": "2026-12-14", "名": "a"}, {"日付": "", "名": "b"}])
        self.assertEqual(records[0]["日付"], "令和8年12月14日")

    # --- U4137 行数の上限で表を分ける ---

    # 上限ちょうどの件数では表が一つだけになることを確かめる
    def test_split_exact_limit_gives_one_table(self):
        records = [{"a": str(i)} for i in range(3)]
        tables = table_print.split_markdown_tables(records, ["a"], "一覧", 3)
        self.assertEqual(len(tables), 1)

    # 上限を超えると表が分かれ、各表に同じ見出しが付くことを確かめる
    def test_split_over_limit_repeats_heading(self):
        records = [{"a": str(i)} for i in range(5)]
        tables = table_print.split_markdown_tables(records, ["a"], "一覧", 2)
        self.assertEqual(len(tables), 3)
        for table in tables:
            self.assertTrue(table.startswith("## 一覧\n\n| a |\n"))
        # 最後の表には残りの 1 件だけが入る
        self.assertEqual(tables[-1].count("| --- |"), 1)
        self.assertIn("| 4 |", tables[-1])

    # 件数が 0 の時は表が無く、空のリストになることを確かめる
    def test_split_empty_records(self):
        self.assertEqual(table_print.split_markdown_tables([], ["a"], "一覧", 2), [])

    # 上限が 0 以下、整数でない、真偽値のときは ValueError になることを確かめる
    def test_split_invalid_limit_rejected(self):
        for bad in (0, -1, 1.5, "2", True, None):
            with self.assertRaises(ValueError):
                table_print.split_markdown_tables([{"a": "1"}], ["a"], "一覧", bad)

    # 列の名前が重複していると ValueError になることを確かめる
    def test_split_duplicate_columns_rejected(self):
        with self.assertRaises(ValueError):
            table_print.split_markdown_tables([], ["a", "a"], "一覧", 2)


if __name__ == "__main__":
    unittest.main()
