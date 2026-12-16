# 記録の表の合計行（U4125）、列の揃え（U4126）、CSV の読み戻し（U4129）、見出しの並べ替え（U4131）の試験。
# 正しい例、不正な例、境界（空、欠損、重複）を確かめる。一時フォルダも外部通信も使わない。
# {"責務":{"test_table_extras_r14":"table_extras の四つの機能を正常系・不正系・境界で確かめる"},
#  "処理":["add_total_row は数の列の合計、欠損、数でない値、列の重複を確かめる","divider_line と to_markdown_aligned は右寄せ・左寄せの区切り行を確かめる","read_csv_rows と check_csv_round_trip は CSV の読み戻しと元の記録との一致を確かめる","sort_by_heading は文字コード順と同じ見出しの元の順を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（一時フォルダも使わない）","通信":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import table_extras  # noqa: E402


class AddTotalRowTest(unittest.TestCase):
    # 正しい例: 数の列だけを合計し、他の列は空欄（None）の行を末尾に足す
    def test_sums_number_columns_only(self):
        records = [{"名前": "a", "数": 2, "点": 1.5}, {"名前": "b", "数": 3, "点": 2.5}]
        result = table_extras.add_total_row(records, ["名前", "数", "点"], ["数", "点"])
        self.assertEqual(len(result), 3)
        self.assertEqual(result[-1], {"名前": None, "数": 5, "点": 4.0})

    # 欠損（キーが無い・None）は数えない
    def test_missing_values_not_counted(self):
        records = [{"数": 2}, {"数": None}, {"名前": "c"}, {"数": 4}]
        result = table_extras.add_total_row(records, ["名前", "数"], ["数"])
        self.assertEqual(result[-1]["数"], 6)

    # 元の記録は書き換えない
    def test_does_not_mutate_input(self):
        records = [{"数": 1}]
        table_extras.add_total_row(records, ["数"], ["数"])
        self.assertEqual(records, [{"数": 1}])

    # 件が無ければ、合計は 0 の行だけ（境界）
    def test_empty_records_gives_zero_row(self):
        result = table_extras.add_total_row([], ["数"], ["数"])
        self.assertEqual(result, [{"数": 0}])

    # 数の列が一つも無ければ、全部空欄の行（境界）
    def test_no_number_columns(self):
        result = table_extras.add_total_row([{"名前": "a"}], ["名前"], [])
        self.assertEqual(result[-1], {"名前": None})

    # 数でない値（文字列、真偽値）が混じれば、行番号つきの ValueError
    def test_non_number_raises_with_row(self):
        for bad in ("3", True):
            with self.assertRaises(ValueError) as ctx:
                table_extras.add_total_row([{"数": 1}, {"数": bad}], ["数"], ["数"])
            self.assertIn("行 2", str(ctx.exception))

    # 数の列が表の列に無ければ ValueError
    def test_number_column_not_in_columns_raises(self):
        with self.assertRaises(ValueError):
            table_extras.add_total_row([], ["名前"], ["数"])

    # 列の名前が重複すれば ValueError
    def test_duplicate_columns_raise(self):
        with self.assertRaises(ValueError):
            table_extras.add_total_row([], ["数", "数"], ["数"])


class DividerLineTest(unittest.TestCase):
    # 正しい例: 数の列は右寄せ、それ以外は左寄せ
    def test_right_for_numbers_left_otherwise(self):
        self.assertEqual(table_extras.divider_line(["名前", "数", "点"], ["数", "点"]), "| :--- | ---: | ---: |")

    # 数の列が無ければ、すべて左寄せ
    def test_all_left_without_numbers(self):
        self.assertEqual(table_extras.divider_line(["a", "b"], []), "| :--- | :--- |")

    # 列が空なら空文字（境界）
    def test_empty_columns(self):
        self.assertEqual(table_extras.divider_line([], []), "")

    # 数の列が表の列に無ければ、重複があれば ValueError
    def test_invalid_raises(self):
        with self.assertRaises(ValueError):
            table_extras.divider_line(["a"], ["b"])
        with self.assertRaises(ValueError):
            table_extras.divider_line(["a", "a"], [])


class ToMarkdownAlignedTest(unittest.TestCase):
    # 正しい例: 表の二行目だけが揃えの指定を持ち、データ行は元の表と同じ
    def test_only_divider_changes(self):
        records = [{"名前": "a|b", "数": 1}, {"名前": "c"}]
        text = table_extras.to_markdown_aligned(records, ["名前", "数"], ["数"])
        lines = text.split("\n")
        self.assertEqual(lines[0], "| 名前 | 数 |")
        self.assertEqual(lines[1], "| :--- | ---: |")
        self.assertEqual(lines[2], "| a\\|b | 1 |")
        self.assertEqual(lines[3], "| c |  |")
        self.assertTrue(text.endswith("\n"))

    # 件が無ければ、見出しと区切り行だけ（境界）
    def test_no_records(self):
        text = table_extras.to_markdown_aligned([], ["数"], ["数"])
        self.assertEqual(text, "| 数 |\n| ---: |\n")

    # 列が空なら空文字（境界）
    def test_no_columns(self):
        self.assertEqual(table_extras.to_markdown_aligned([{}], [], []), "")


class ReadCsvRowsTest(unittest.TestCase):
    # 正しい例: 見出しを鍵にした辞書の並び
    def test_reads_rows(self):
        self.assertEqual(table_extras.read_csv_rows("a,b\n1,2\n"), [{"a": "1", "b": "2"}])

    # 空文字なら空のリスト（境界）
    def test_empty_text(self):
        self.assertEqual(table_extras.read_csv_rows(""), [])

    # 見出しだけなら件は無い（境界）
    def test_header_only(self):
        self.assertEqual(table_extras.read_csv_rows("a,b\n"), [])

    # 引用符の中の改行とカンマを、一つの欄として読む
    def test_quoted_newline_and_comma(self):
        rows = table_extras.read_csv_rows('a,b\n"x,y\nz","q""r"\n')
        self.assertEqual(rows, [{"a": "x,y\nz", "b": 'q"r'}])

    # 見出しが一列で、空欄の件（空の行）は空文字として読む（境界）
    def test_single_column_blank_row(self):
        self.assertEqual(table_extras.read_csv_rows("a\n\nb\n"), [{"a": ""}, {"a": "b"}])

    # 欄の数が見出しと違えば、行番号つきの ValueError
    def test_field_count_mismatch_raises(self):
        with self.assertRaises(ValueError) as ctx:
            table_extras.read_csv_rows("a,b\n1,2\n3\n")
        self.assertIn("行 2", str(ctx.exception))

    # 見出しが重複すれば ValueError
    def test_duplicate_header_raises(self):
        with self.assertRaises(ValueError):
            table_extras.read_csv_rows("a,a\n1,2\n")

    # 文字列でなければ ValueError
    def test_non_string_raises(self):
        with self.assertRaises(ValueError):
            table_extras.read_csv_rows(None)


class CheckCsvRoundTripTest(unittest.TestCase):
    # 正しい例: カンマ、引用符、改行を含む値も元の記録と一致する
    def test_round_trip_matches(self):
        records = [{"名前": 'a,b "c"\nd', "数": 3}, {"名前": "x"}]
        rows = table_extras.check_csv_round_trip(records, ["名前", "数"])
        self.assertEqual(rows, [{"名前": 'a,b "c"\nd', "数": "3"}, {"名前": "x", "数": ""}])

    # 件が空なら、見出しだけで一致する（境界）
    def test_empty_records(self):
        self.assertEqual(table_extras.check_csv_round_trip([], ["a"]), [])

    # 単一の列で値が空（欠損）の件も一致する（境界）
    def test_single_column_empty_value(self):
        self.assertEqual(table_extras.check_csv_round_trip([{"a": None}, {"a": "b"}], ["a"]), [{"a": ""}, {"a": "b"}])

    # 列が空なのに件がある時は一致しない（ValueError）
    def test_no_columns_with_records_raises(self):
        with self.assertRaises(ValueError):
            table_extras.check_csv_round_trip([{"a": 1}], [])

    # 列の名前が重複すれば、to_csv の ValueError がそのまま出る
    def test_duplicate_columns_raise(self):
        with self.assertRaises(ValueError):
            table_extras.check_csv_round_trip([], ["a", "a"])


class SortByHeadingTest(unittest.TestCase):
    # 正しい例: 見出しの文字コード順に並ぶ（日本語の見出しも code point 順）
    def test_codepoint_order(self):
        entries = [("ぬ", 1), ("あ", 2), ("B", 3), ("a", 4)]
        self.assertEqual(
            table_extras.sort_by_heading(entries),
            [("B", 3), ("a", 4), ("あ", 2), ("ぬ", 1)],
        )

    # 同じ見出しは元の順を保つ（安定ソート）
    def test_same_heading_keeps_order(self):
        entries = [("b", 1), ("a", 2), ("b", 3), ("a", 4)]
        self.assertEqual(table_extras.sort_by_heading(entries), [("a", 2), ("a", 4), ("b", 1), ("b", 3)])

    # 元の並びは書き換えない
    def test_does_not_mutate_input(self):
        entries = [("b", 1), ("a", 2)]
        table_extras.sort_by_heading(entries)
        self.assertEqual(entries, [("b", 1), ("a", 2)])

    # 空の並びは空（境界）
    def test_empty(self):
        self.assertEqual(table_extras.sort_by_heading([]), [])

    # 二つ組でない、または見出しが文字列でなければ ValueError
    def test_invalid_entries_raise(self):
        for bad in ([("a",)], [["a", 1]], [(1, "x")]):
            with self.assertRaises(ValueError):
                table_extras.sort_by_heading(bad)


if __name__ == "__main__":
    unittest.main()
