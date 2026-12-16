#!/usr/bin/env python3
# medicine_stock.stock_days_left の試験。在庫の日数の切り捨てと、不正な入力の ValueError を確かめる。
import unittest

from medicine_stock import stock_days_left


class StockDaysLeftTest(unittest.TestCase):
    # {"責務":{"StockDaysLeftTest":"stock_days_left の正しい計算と不正入力の扱いを試験する"},"フィールド":{}}

    def test_在庫が足りる日数を切り捨てて返す(self):
        # 30 錠を一日 2 錠で割ると 15 日
        self.assertEqual(stock_days_left(30, 2), 15)
        # 10 錠を一日 3 錠で割ると 3.33… なので切り捨てて 3 日
        self.assertEqual(stock_days_left(10, 3), 3)
        # 在庫が 0 なら 0 日
        self.assertEqual(stock_days_left(0, 1), 0)
        # 小数の一日の量も、分数で正確に切り捨てる（0.5 錠ずつなら 1 錠で 2 日）
        self.assertEqual(stock_days_left(1, 0.5), 2)

    def test_在庫が負や一日の量が0以下だとValueError(self):
        with self.assertRaises(ValueError):
            stock_days_left(-1, 1)
        with self.assertRaises(ValueError):
            stock_days_left(10, 0)
        with self.assertRaises(ValueError):
            stock_days_left(10, -2)

    def test_数でない入力はValueError(self):
        with self.assertRaises(ValueError):
            stock_days_left("10", 1)
        # bool は数量として受け付けない
        with self.assertRaises(ValueError):
            stock_days_left(True, 1)
        with self.assertRaises(ValueError):
            stock_days_left(10, float("nan"))


if __name__ == "__main__":
    unittest.main()
