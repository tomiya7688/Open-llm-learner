# yogurt_ferment（U5214）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"ヨーグルトの発酵時間を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from yogurt_ferment import yogurt_ferment


class YogurtFermentTest(unittest.TestCase):
    # {"責務":{"YogurtFermentTest":"yogurt_ferment の計算、単位、拒否する入力を試験する"}}

    # 試験名: 基準の 40 度では 8 時間になる
    def test_reference_temperature_gives_eight_hours(self):
        self.assertEqual(yogurt_ferment(40, 500)["時間"], 8.0)

    # 試験名: 温度が 1 度上がるごとに時間が一割ずつ短くなる
    def test_each_degree_shortens_by_ten_percent(self):
        # 41 度は 8 × 0.9 = 7.2 時間
        self.assertEqual(yogurt_ferment(41, 500)["時間"], 7.2)
        # 42 度は 8 × 0.81 = 6.48 で、小数第一位に丸めて 6.5 時間
        self.assertEqual(yogurt_ferment(42, 500)["時間"], 6.5)

    # 試験名: 基準より低い温度では時間が延びる
    def test_lower_temperature_takes_longer(self):
        # 39 度は 8 ÷ 0.9 = 8.888... で 8.9 時間
        self.assertEqual(yogurt_ferment(39, 500)["時間"], 8.9)

    # 試験名: 結果の単位と表示の形（辞書）を確かめる
    def test_returns_unit_and_shape(self):
        self.assertEqual(yogurt_ferment(40, 500), {"時間": 8.0, "単位": "時間"})

    # 試験名: 温度の範囲外や乳の量が 0 以下の時は ValueError にする
    def test_rejects_out_of_range_inputs(self):
        with self.assertRaises(ValueError):
            yogurt_ferment(19, 500)
        with self.assertRaises(ValueError):
            yogurt_ferment(51, 500)
        with self.assertRaises(ValueError):
            yogurt_ferment(40, 0)
        with self.assertRaises(ValueError):
            yogurt_ferment(40, -100)

    # 試験名: 数値でない入力や有限でない入力は ValueError にする
    def test_rejects_non_numeric_and_non_finite(self):
        with self.assertRaises(ValueError):
            yogurt_ferment("40", 500)
        with self.assertRaises(ValueError):
            yogurt_ferment(True, 500)
        with self.assertRaises(ValueError):
            yogurt_ferment(40, float("nan"))


if __name__ == "__main__":
    unittest.main()
