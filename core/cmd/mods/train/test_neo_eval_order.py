# neo_eval_order の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"基準の先頭化、残りの順序の保持、基準の欠落・重複・空の名前・型の拒否を試験する"}}
import unittest

from neo_eval_order import order_series


class OrderSeriesTest(unittest.TestCase):
    # {"責務":{"OrderSeriesTest":"order_series の正常系と拒否系を試験する"}}

    # 試験名: 基準が先頭になり、残りは元の順を保つ
    def test_baseline_first_rest_in_order(self):
        self.assertEqual(order_series(["a", "base", "b", "c"], "base"), ["base", "a", "b", "c"])

    # 試験名: 基準が既に先頭なら、並びは変わらない
    def test_baseline_already_first(self):
        self.assertEqual(order_series(["base", "x", "y"], "base"), ["base", "x", "y"])

    # 試験名: 元の list は変更されない
    def test_input_not_modified(self):
        names = ["a", "base"]
        order_series(names, "base")
        self.assertEqual(names, ["a", "base"])

    # 試験名: 基準が無いと ValueError になる
    def test_missing_baseline_raises_value_error(self):
        with self.assertRaises(ValueError):
            order_series(["a", "b"], "base")

    # 試験名: 名前が重複すると ValueError になる
    def test_duplicate_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            order_series(["base", "a", "a"], "base")

    # 試験名: 空、または空白のみの名前は ValueError になる
    def test_empty_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            order_series(["base", ""], "base")
        with self.assertRaises(ValueError):
            order_series(["base", "  "], "base")

    # 試験名: 型が違うと TypeError になる
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            order_series("base", "base")
        with self.assertRaises(TypeError):
            order_series(["base", 1], "base")
        with self.assertRaises(TypeError):
            order_series(["base"], None)


if __name__ == "__main__":
    unittest.main()
