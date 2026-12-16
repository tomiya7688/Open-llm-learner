#!/usr/bin/env python3
# 記録の行の絞り込みの試験（第十四陣・U4142）: row_filter.filter_rows が、等しい行だけを残し、欠損と列の無い例を設計どおりに扱うことを確かめる。
# {"責務":{"RowFilterR14Test":"row_filter の filter_rows が、設計の全項目どおりに動くことを確かめる"},
#  "処理":["正しい例で等しい行だけが元の順に残ることを確かめる","欠損（キー無し・None・空文字）が等しくないとみなされることを確かめる","列が無い例と空の一覧を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","通信":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import row_filter  # noqa: E402


class RowFilterR14Test(unittest.TestCase):
    # {"責務":{"RowFilterR14Test":"記録の行の絞り込みの試験"},"処理":["U4142 の各項目を個別に確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    # 正しい例で、値が等しい行だけを元の順に残すことを確かめる
    def test_keeps_equal_rows_in_order(self):
        rows = [
            {"名前": "A", "組": "1"},
            {"名前": "B", "組": "2"},
            {"名前": "C", "組": "1"},
        ]
        out = row_filter.filter_rows(rows, "組", "1")
        self.assertEqual(out, [rows[0], rows[2]])

    # 一致する行が無ければ空のリストになることを確かめる
    def test_no_match_returns_empty(self):
        rows = [{"組": "1"}, {"組": "2"}]
        self.assertEqual(row_filter.filter_rows(rows, "組", "9"), [])

    # キーが無い行は等しくないとみなされ、残らないことを確かめる
    def test_missing_key_row_is_dropped(self):
        rows = [{"組": "1"}, {"名前": "B"}]
        self.assertEqual(row_filter.filter_rows(rows, "組", "1"), [{"組": "1"}])

    # None の値の行は等しくないとみなされ、残らないことを確かめる
    def test_none_value_row_is_dropped(self):
        rows = [{"組": None}, {"組": "1"}]
        self.assertEqual(row_filter.filter_rows(rows, "組", "1"), [{"組": "1"}])

    # 空文字の値の行は等しくないとみなされ、残らないことを確かめる
    def test_empty_string_row_is_dropped(self):
        rows = [{"組": ""}, {"組": "1"}]
        self.assertEqual(row_filter.filter_rows(rows, "組", "1"), [{"組": "1"}])

    # 欠損の行は、指定の値が None や空文字でも残らないことを確かめる
    def test_missing_never_matches_none_or_empty(self):
        rows = [{"組": None}, {"名前": "B"}, {"組": ""}]
        self.assertEqual(row_filter.filter_rows(rows, "組", None), [])
        self.assertEqual(row_filter.filter_rows(rows, "組", ""), [])

    # どの行にも無い列は ValueError になることを確かめる
    def test_unknown_column_raises(self):
        rows = [{"名前": "A"}, {"名前": "B"}]
        with self.assertRaises(ValueError):
            row_filter.filter_rows(rows, "組", "1")

    # 空の一覧は、列の有無に関係なく空の結果になることを確かめる
    def test_empty_records_returns_empty(self):
        self.assertEqual(row_filter.filter_rows([], "組", "1"), [])

    # records が一覧でない時、または行が辞書でない時は ValueError になることを確かめる
    def test_invalid_records_raise(self):
        with self.assertRaises(ValueError):
            row_filter.filter_rows({"組": "1"}, "組", "1")
        with self.assertRaises(ValueError):
            row_filter.filter_rows(["組"], "組", "1")


if __name__ == "__main__":
    unittest.main()
