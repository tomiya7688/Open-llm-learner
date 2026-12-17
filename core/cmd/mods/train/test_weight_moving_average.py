# weight_moving_average（U5423）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"体重の移動平均の計算と、拒否する入力を試験する"}}
import unittest

from weight_moving_average import weight_moving_average


class WeightMovingAverageTest(unittest.TestCase):
    # {"責務":{"WeightMovingAverageTest":"weight_moving_average の移動平均、四捨五入、範囲外の拒否、結果の単位と表示を試験する"}}

    # 試験名: 期間 2 の移動平均は直前 2 件の平均（揃う位置だけ出力する）
    def test_typical_moving_average(self):
        result = weight_moving_average([60, 61, 62, 63], 2)
        self.assertEqual(result["averages"], [60.5, 61.5, 62.5])

    # 試験名: 期間 1 は体重そのもの、期間が件数なら平均は一つ
    def test_period_bounds(self):
        self.assertEqual(weight_moving_average([60, 61, 62], 1)["averages"], [60.0, 61.0, 62.0])
        self.assertEqual(weight_moving_average([60, 61, 62], 3)["averages"], [61.0])

    # 試験名: 平均は小数第二位に四捨五入する（(20 + 20.01) ÷ 2 = 20.005 → 20.01）
    def test_rounding_to_two_decimals(self):
        result = weight_moving_average([20, 20.01], 2)
        self.assertEqual(result["averages"], [20.01])
        # 60, 60, 61 の平均 60.333… は 60.33
        self.assertEqual(weight_moving_average([60, 60, 61], 3)["averages"], [60.33])

    # 試験名: 負の値や範囲外の体重・期間は ValueError
    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            weight_moving_average([19.9, 60], 1)
        with self.assertRaises(ValueError):
            weight_moving_average([60, 300.1], 1)
        with self.assertRaises(ValueError):
            weight_moving_average([60, 61], 0)
        with self.assertRaises(ValueError):
            weight_moving_average([60, 61], 3)
        with self.assertRaises(ValueError):
            weight_moving_average([], 1)

    # 試験名: 数値でない入力（bool、文字列、NaN）は ValueError
    def test_rejects_non_numeric(self):
        with self.assertRaises(ValueError):
            weight_moving_average([True, 60], 1)
        with self.assertRaises(ValueError):
            weight_moving_average(["60", 61], 1)
        with self.assertRaises(ValueError):
            weight_moving_average([float("nan"), 60], 1)
        with self.assertRaises(ValueError):
            weight_moving_average([60, 61], True)

    # 試験名: 結果の単位（キログラム）と表示の形
    def test_unit_and_text(self):
        result = weight_moving_average([60, 61, 62, 63], 2)
        self.assertEqual(result["unit"], "キログラム")
        self.assertEqual(result["text"], "期間 2 日の移動平均は 60.50、61.50、62.50 キログラムです")


if __name__ == "__main__":
    unittest.main()
