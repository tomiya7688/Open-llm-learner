#!/usr/bin/env python3
# 注文の一覧と合計（U3617）の試験: 日付と品目ごとの合計、並び順、注文の番号の重複、不正な入力。
# {"責務":{"OrderSlipTest":"order_slip.order_slip が設計どおりの合計・重複一覧と ValueError を返すことを確かめる"},
#  "処理":["日付と品目ごとの合計と並び順を確かめる","注文の番号の重複を確かめる","空の入力と不正な入力を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import order_slip  # noqa: E402


class OrderSlipTest(unittest.TestCase):
    # {"責務":{"OrderSlipTest":"注文の一覧と合計の試験"},"処理":["合計・重複・エラーを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_totals_by_date_and_item_sorted(self):
        # {"責務":{"test_totals_by_date_and_item_sorted":"日付と品目ごとの数量の合計が日付順・品目順に並ぶことを確かめる"},"処理":["同じ日付・品目の合計と並びを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [
            ("A1", "2026-03-02", "りんご", 2),
            ("A2", "2026-03-01", "みかん", 1),
            ("A3", "2026-03-02", "りんご", 3),
            ("A4", "2026-03-02", "なし", 1),
        ]
        r = order_slip.order_slip(rows)
        self.assertEqual(r["totals"], [
            {"date": "2026-03-01", "item": "みかん", "qty": 1},
            {"date": "2026-03-02", "item": "なし", "qty": 1},
            {"date": "2026-03-02", "item": "りんご", "qty": 5},
        ])
        self.assertEqual(r["duplicate_orders"], [])

    def test_duplicate_order_numbers_listed_once_sorted(self):
        # {"責務":{"test_duplicate_order_numbers_listed_once_sorted":"2 回以上の注文の番号が一つずつ番号順に並ぶことを確かめる"},"処理":["3 回と 2 回出る番号の一覧を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [
            ("B2", "2026-03-01", "a", 1),
            ("B1", "2026-03-01", "a", 1),
            ("B2", "2026-03-01", "b", 1),
            ("B1", "2026-03-02", "a", 1),
            ("B1", "2026-03-03", "a", 1),
            ("C9", "2026-03-03", "a", 1),
        ]
        r = order_slip.order_slip(rows)
        self.assertEqual(r["duplicate_orders"], ["B1", "B2"])

    def test_empty_rows_gives_empty_result(self):
        # {"責務":{"test_empty_rows_gives_empty_result":"行が無い時に合計と重複が空になることを確かめる"},"処理":["空の結果を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(order_slip.order_slip([]), {"totals": [], "duplicate_orders": []})

    def test_bad_date_raises_value_error(self):
        # {"責務":{"test_bad_date_raises_value_error":"ISO 形式でない日付と存在しない日付が ValueError になることを確かめる"},"処理":["斜線区切り・桁不足・存在しない日付を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            order_slip.order_slip([("A", "2026/03/01", "a", 1)])
        with self.assertRaises(ValueError):
            order_slip.order_slip([("A", "2026-3-1", "a", 1)])
        with self.assertRaises(ValueError):
            order_slip.order_slip([("A", "2026-02-29", "a", 1)])

    def test_zero_or_negative_quantity_raises_value_error(self):
        # {"責務":{"test_zero_or_negative_quantity_raises_value_error":"数量 0 以下が ValueError になることを確かめる"},"処理":["数量 0 と -2 を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            order_slip.order_slip([("A", "2026-03-01", "a", 0)])
        with self.assertRaises(ValueError):
            order_slip.order_slip([("A", "2026-03-01", "a", -2)])

    def test_bad_row_shape_and_types_raise_value_error(self):
        # {"責務":{"test_bad_row_shape_and_types_raise_value_error":"要素数・空の番号と品目・小数・bool の数量が ValueError になることを確かめる"},"処理":["要素数不足、空の番号、空の品目、小数と bool の数量を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            order_slip.order_slip([("A", "2026-03-01", "a")])
        with self.assertRaises(ValueError):
            order_slip.order_slip([("", "2026-03-01", "a", 1)])
        with self.assertRaises(ValueError):
            order_slip.order_slip([("A", "2026-03-01", "", 1)])
        with self.assertRaises(ValueError):
            order_slip.order_slip([("A", "2026-03-01", "a", 1.5)])
        with self.assertRaises(ValueError):
            order_slip.order_slip([("A", "2026-03-01", "a", True)])


if __name__ == "__main__":
    unittest.main()
