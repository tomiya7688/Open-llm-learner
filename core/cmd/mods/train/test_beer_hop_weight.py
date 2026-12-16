# beer_hop_weight（U5021）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"ホップの重さを求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from beer_hop_weight import beer_hop_weight


class BeerHopWeightTest(unittest.TestCase):
    # {"責務":{"BeerHopWeightTest":"beer_hop_weight の計算結果、単位と表示の形、拒否する入力を試験する"}}

    # 試験名: 苦味に麦汁の量を掛けて利用率で割る計算を代表的な値で確かめる
    def test_formula_with_typical_values(self):
        # 20 リットル、苦味 30 IBU、利用率 0.25 なら 30 × 20 ÷ 0.25 = 2400
        self.assertEqual(beer_hop_weight(20, 30, 0.25), 2400.0)
        # 10 リットル、苦味 40 IBU、利用率 0.5 なら 800
        self.assertEqual(beer_hop_weight(10, 40, 0.5), 800.0)
        # 利用率 1 のとき、苦味に麦汁の量を掛けた値そのものになる
        self.assertEqual(beer_hop_weight(5, 12, 1), 60.0)

    # 試験名: 結果は小数第一位に四捨五入して返す
    def test_rounds_to_one_decimal(self):
        # 3 × 10 ÷ 0.3 = 100.0 の誤差を避けて丸める
        self.assertEqual(beer_hop_weight(3, 10, 0.3), 100.0)
        # 1 × 1 ÷ 0.7 = 1.428… は 1.4
        self.assertEqual(beer_hop_weight(1, 1, 0.7), 1.4)

    # 試験名: 負の値や範囲外の入力は ValueError にする
    def test_rejects_negative_or_out_of_range(self):
        with self.assertRaises(ValueError):
            beer_hop_weight(-1, 30, 0.25)
        with self.assertRaises(ValueError):
            beer_hop_weight(20, -30, 0.25)
        # 利用率が 0 や 1 を超える値は拒否する
        with self.assertRaises(ValueError):
            beer_hop_weight(20, 30, 0)
        with self.assertRaises(ValueError):
            beer_hop_weight(20, 30, 1.5)

    # 試験名: 数値でない、有限でない入力は ValueError にする
    def test_rejects_non_numeric_or_non_finite(self):
        with self.assertRaises(ValueError):
            beer_hop_weight("20", 30, 0.25)
        with self.assertRaises(ValueError):
            beer_hop_weight(True, 30, 0.25)
        with self.assertRaises(ValueError):
            beer_hop_weight(float("inf"), 30, 0.25)
        with self.assertRaises(ValueError):
            beer_hop_weight(20, float("nan"), 0.25)

    # 試験名: 結果は float で、単位（グラム）の数値だけを返す
    def test_result_is_float_grams(self):
        result = beer_hop_weight(20, 30, 0.25)
        self.assertIsInstance(result, float)


if __name__ == "__main__":
    unittest.main()
