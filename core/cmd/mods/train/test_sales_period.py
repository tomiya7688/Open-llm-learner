#!/usr/bin/env python3
# 売上の期間集計（U3616）の試験: 期間の両端、店別の合計と差、期間外の行、期間の順序、不正な入力。
# {"責務":{"SalesPeriodTest":"sales_period.sales_period が設計どおりの集計と ValueError を返すことを確かめる"},
#  "処理":["期間の両端を含むことと店別の合計・差を確かめる","期間外の行と店の並びを確かめる","期間の順序と不正な入力を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sales_period  # noqa: E402

CUR = ("2026-03-01", "2026-03-31")
PREV = ("2026-02-01", "2026-02-28")


class SalesPeriodTest(unittest.TestCase):
    # {"責務":{"SalesPeriodTest":"売上の期間集計の試験"},"処理":["集計結果とエラーを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_totals_and_diff_per_store(self):
        # {"責務":{"test_totals_and_diff_per_store":"店ごとの今の期間・前の期間の合計と差を確かめる"},"処理":["2 店の合計と差を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [
            ("2026-03-05", "本店", 1000),
            ("2026-03-20", "本店", 500),
            ("2026-02-10", "本店", 800),
            ("2026-03-02", "支店", 300),
            ("2026-02-03", "支店", 400),
        ]
        r = sales_period.sales_period(rows, CUR, PREV)
        self.assertEqual(r, [
            {"store": "支店", "current": 300, "previous": 400, "diff": -100},
            {"store": "本店", "current": 1500, "previous": 800, "diff": 700},
        ])

    def test_both_ends_are_included(self):
        # {"責務":{"test_both_ends_are_included":"期間の開始日と終了日の当日の売上が数えられることを確かめる"},"処理":["両端の日付の行を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [("2026-03-01", "A", 1), ("2026-03-31", "A", 2)]
        r = sales_period.sales_period(rows, CUR, PREV)
        self.assertEqual(r[0]["current"], 3)

    def test_rows_outside_both_periods_are_ignored(self):
        # {"責務":{"test_rows_outside_both_periods_are_ignored":"どちらの期間にも入らない行が集計されず、その店も一覧に出ないことを確かめる"},"処理":["期間の前後の行だけの店が除かれることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [("2026-04-01", "遠方", 999), ("2026-01-31", "遠方", 999)]
        self.assertEqual(sales_period.sales_period(rows, CUR, PREV), [])

    def test_store_only_in_previous_period_appears(self):
        # {"責務":{"test_store_only_in_previous_period_appears":"前の期間だけに売上がある店が、今の期間 0 として出ることを確かめる"},"処理":["前の期間だけの店の差がマイナスになることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        r = sales_period.sales_period([("2026-02-02", "閉店", 700)], CUR, PREV)
        self.assertEqual(r, [{"store": "閉店", "current": 0, "previous": 700, "diff": -700}])

    def test_empty_rows_gives_empty_list(self):
        # {"責務":{"test_empty_rows_gives_empty_list":"行が無い時に空の一覧になることを確かめる"},"処理":["空の list の結果を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(sales_period.sales_period([], CUR, PREV), [])

    def test_reversed_period_raises_value_error(self):
        # {"責務":{"test_reversed_period_raises_value_error":"終了日が開始日より前の期間が ValueError になることを確かめる"},"処理":["今の期間と前の期間それぞれで確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            sales_period.sales_period([], ("2026-03-31", "2026-03-01"), PREV)
        with self.assertRaises(ValueError):
            sales_period.sales_period([], CUR, ("2026-02-28", "2026-02-01"))

    def test_bad_date_format_raises_value_error(self):
        # {"責務":{"test_bad_date_format_raises_value_error":"ISO 形式でない日付と存在しない日付が ValueError になることを確かめる"},"処理":["斜線区切り・桁不足・存在しない日付を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            sales_period.sales_period([("2026/03/05", "A", 1)], CUR, PREV)
        with self.assertRaises(ValueError):
            sales_period.sales_period([("2026-3-5", "A", 1)], CUR, PREV)
        with self.assertRaises(ValueError):
            sales_period.sales_period([("2026-02-30", "A", 1)], CUR, PREV)
        with self.assertRaises(ValueError):
            sales_period.sales_period([], ("2026-03-01", "2026/03/31"), PREV)

    def test_bad_row_and_amount_raise_value_error(self):
        # {"責務":{"test_bad_row_and_amount_raise_value_error":"行の要素数・店・金額の誤りが ValueError になることを確かめる"},"処理":["要素数、空の店、小数・bool・文字列の金額を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            sales_period.sales_period([("2026-03-05", "A")], CUR, PREV)
        with self.assertRaises(ValueError):
            sales_period.sales_period([("2026-03-05", "", 1)], CUR, PREV)
        with self.assertRaises(ValueError):
            sales_period.sales_period([("2026-03-05", "A", 1.5)], CUR, PREV)
        with self.assertRaises(ValueError):
            sales_period.sales_period([("2026-03-05", "A", True)], CUR, PREV)
        with self.assertRaises(ValueError):
            sales_period.sales_period([("2026-03-05", "A", "100")], CUR, PREV)


if __name__ == "__main__":
    unittest.main()
