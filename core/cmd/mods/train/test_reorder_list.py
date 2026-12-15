#!/usr/bin/env python3
# 発注が必要な品目の一覧（U3615）の試験: 下回る品目の抽出、単位への切り上げ、入力順、不正な行の拒否。
# {"責務":{"ReorderListTest":"reorder_list.reorder_list が設計どおりの一覧と ValueError・TypeError を返すことを確かめる"},
#  "処理":["抽出と発注数の切り上げを確かめる","入力順と空の入力を確かめる","不正な行と数の型・範囲を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reorder_list  # noqa: E402


class ReorderListTest(unittest.TestCase):
    # {"責務":{"ReorderListTest":"発注が必要な品目の一覧の試験"},"処理":["一覧の結果とエラーを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_only_items_below_minimum_are_listed(self):
        # {"責務":{"test_only_items_below_minimum_are_listed":"最低在庫を下回る品目だけが一覧に入ることを確かめる"},"処理":["在庫が最低在庫と同じ・多い品目が除かれることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        r = reorder_list.reorder_list([
            ("りんご", 5, 5, 1),
            ("みかん", 6, 5, 1),
            ("なし", 0, 3, 1),
        ])
        self.assertEqual([x["item"] for x in r], ["なし"])

    def test_order_qty_rounds_gap_up_to_unit(self):
        # {"責務":{"test_order_qty_rounds_gap_up_to_unit":"最低在庫との差を単位の倍数に切り上げることを確かめる"},"処理":["差 7 を単位 5 で 10、差 10 を単位 5 で 10、差 1 を単位 12 で 12 と確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        r = reorder_list.reorder_list([
            ("A", 3, 10, 5),
            ("B", 0, 10, 5),
            ("C", 9, 10, 12),
        ])
        self.assertEqual([x["order_qty"] for x in r], [10, 10, 12])

    def test_keeps_input_order_and_fields(self):
        # {"責務":{"test_keeps_input_order_and_fields":"入力の行の順と出力の項目を確かめる"},"処理":["順序と dict の項目を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        r = reorder_list.reorder_list([
            ("後", 1, 4, 1),
            ("先", 2, 4, 1),
        ])
        self.assertEqual(r, [
            {"item": "後", "stock": 1, "minimum": 4, "unit": 1, "order_qty": 3},
            {"item": "先", "stock": 2, "minimum": 4, "unit": 1, "order_qty": 2},
        ])

    def test_empty_rows_gives_empty_list(self):
        # {"責務":{"test_empty_rows_gives_empty_list":"空の入力で空の一覧になることを確かめる"},"処理":["空の list の結果を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(reorder_list.reorder_list([]), [])

    def test_bad_row_shape_raises_value_error(self):
        # {"責務":{"test_bad_row_shape_raises_value_error":"行の要素数・品目・行の形の誤りが ValueError になることを確かめる"},"処理":["要素数不足、空の品目、列でない入力を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            reorder_list.reorder_list([("A", 1, 2)])
        with self.assertRaises(ValueError):
            reorder_list.reorder_list([("", 1, 2, 1)])
        with self.assertRaises(ValueError):
            reorder_list.reorder_list("A")

    def test_negative_or_zero_unit_raises_value_error(self):
        # {"責務":{"test_negative_or_zero_unit_raises_value_error":"負の在庫・最低在庫と単位 0 が ValueError になることを確かめる"},"処理":["在庫 -1、最低在庫 -1、単位 0 を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            reorder_list.reorder_list([("A", -1, 2, 1)])
        with self.assertRaises(ValueError):
            reorder_list.reorder_list([("A", 1, -1, 1)])
        with self.assertRaises(ValueError):
            reorder_list.reorder_list([("A", 1, 2, 0)])

    def test_non_int_number_raises_type_error(self):
        # {"責務":{"test_non_int_number_raises_type_error":"小数・文字列・bool の数が TypeError になることを確かめる"},"処理":["在庫の float、最低在庫の str、単位の bool を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(TypeError):
            reorder_list.reorder_list([("A", 1.5, 2, 1)])
        with self.assertRaises(TypeError):
            reorder_list.reorder_list([("A", 1, "2", 1)])
        with self.assertRaises(TypeError):
            reorder_list.reorder_list([("A", 1, 2, True)])


if __name__ == "__main__":
    unittest.main()
