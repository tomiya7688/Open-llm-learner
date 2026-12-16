# rain_tank_fill（U5211）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"雨水タンクの貯まる量を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from rain_tank_fill import rain_tank_fill


class RainTankFillTest(unittest.TestCase):
    # {"責務":{"RainTankFillTest":"rain_tank_fill の計算、単位、拒否する入力を試験する"}}

    # 試験名: 面積と雨量と効率を掛けて整数リットルになる
    def test_multiplies_area_rain_and_efficiency(self):
        # 20 平方メートル、10 ミリメートル、効率 0.8 で 160 リットル
        self.assertEqual(rain_tank_fill(20, 10, 0.8)["量"], 160)
        # 面積 50、雨量 2.5、効率 1 で 125 リットル
        self.assertEqual(rain_tank_fill(50, 2.5, 1)["量"], 125)

    # 試験名: 小数第一位で四捨五入して整数リットルにする
    def test_rounds_to_integer_liters(self):
        # 3 平方メートル、1 ミリメートル、効率 0.5 で 1.5 リットル、四捨五入して 2 リットル
        self.assertEqual(rain_tank_fill(3, 1, 0.5)["量"], 2)
        # 1 平方メートル、1 ミリメートル、効率 0.4 で 0.4 リットル、四捨五入して 0 リットル
        self.assertEqual(rain_tank_fill(1, 1, 0.4)["量"], 0)

    # 試験名: 結果の単位と表示の形（辞書）を確かめる
    def test_returns_unit_and_shape(self):
        self.assertEqual(rain_tank_fill(20, 10, 0.8), {"量": 160, "単位": "リットル"})

    # 試験名: 雨量 0 は 0 リットルになり、面積 0 以下や効率の範囲外は ValueError にする
    def test_rejects_out_of_range_inputs(self):
        self.assertEqual(rain_tank_fill(20, 0, 0.8)["量"], 0)
        with self.assertRaises(ValueError):
            rain_tank_fill(0, 10, 0.8)
        with self.assertRaises(ValueError):
            rain_tank_fill(-5, 10, 0.8)
        with self.assertRaises(ValueError):
            rain_tank_fill(20, -1, 0.8)
        with self.assertRaises(ValueError):
            rain_tank_fill(20, 10, 0)
        with self.assertRaises(ValueError):
            rain_tank_fill(20, 10, 1.5)

    # 試験名: 数値でない入力や有限でない入力は ValueError にする
    def test_rejects_non_numeric_and_non_finite(self):
        with self.assertRaises(ValueError):
            rain_tank_fill("20", 10, 0.8)
        with self.assertRaises(ValueError):
            rain_tank_fill(True, 10, 0.8)
        with self.assertRaises(ValueError):
            rain_tank_fill(float("inf"), 10, 0.8)
        with self.assertRaises(ValueError):
            rain_tank_fill(20, float("nan"), 0.8)


if __name__ == "__main__":
    unittest.main()
