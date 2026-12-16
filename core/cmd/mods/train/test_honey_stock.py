# honey_stock（U4702）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"瓶の重さと本数から蜂蜜の総量を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from honey_stock import honey_stock_kg


class HoneyStockKgTest(unittest.TestCase):
    # {"責務":{"HoneyStockKgTest":"honey_stock_kg の計算結果と拒否する入力を試験する"}}

    # 瓶の大きさと本数の積を、キログラムに直して小数第二位に丸める
    def test_multiplies_jar_weight_and_count_in_kg(self):
        # 500 g の瓶が 3 本で 1.5 kg
        self.assertEqual(honey_stock_kg(500, 3), 1.5)
        # 333 g の瓶が 7 本で 2331 g、2.331 kg を 2.33 kg に丸める
        self.assertEqual(honey_stock_kg(333, 7), 2.33)

    # 本数が 1 未満、整数でない、bool の時は ValueError にする
    def test_rejects_invalid_count(self):
        with self.assertRaises(ValueError):
            honey_stock_kg(500, 0)
        with self.assertRaises(ValueError):
            honey_stock_kg(500, 1.5)
        with self.assertRaises(ValueError):
            honey_stock_kg(500, True)

    # 瓶の重さが 0 以下、数値でない時は ValueError にする
    def test_rejects_invalid_jar_weight(self):
        with self.assertRaises(ValueError):
            honey_stock_kg(0, 3)
        with self.assertRaises(ValueError):
            honey_stock_kg("500", 3)
        with self.assertRaises(ValueError):
            honey_stock_kg(float("nan"), 3)


if __name__ == "__main__":
    unittest.main()
