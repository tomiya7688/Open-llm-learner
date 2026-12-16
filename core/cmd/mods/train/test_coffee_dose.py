# coffee_dose（U5213）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"コーヒーの豆の量を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from coffee_dose import coffee_dose


class CoffeeDoseTest(unittest.TestCase):
    # {"責務":{"CoffeeDoseTest":"coffee_dose の計算、単位、拒否する入力を試験する"}}

    # 試験名: 湯の総量を濃さの比で割って豆の量を求める
    def test_divides_total_water_by_ratio(self):
        # 2 杯、一杯 150 ミリリットル、普通（比 16）なら総量 300 ÷ 16 = 18.75 で 19.0 グラム
        self.assertEqual(coffee_dose(2, 150, "普通")["グラム"], 19.0)
        # 1 杯、一杯 150 ミリリットル、薄め（比 15）なら 10 グラム
        self.assertEqual(coffee_dose(1, 150, "薄め")["グラム"], 10.0)

    # 試験名: 0.5 グラム単位に丸める
    def test_rounds_to_half_gram(self):
        # 1 杯、一杯 100 ミリリットル、普通なら 100 ÷ 16 = 6.25 で 6.5 グラム（四捨五入）
        self.assertEqual(coffee_dose(1, 100, "普通")["グラム"], 6.5)
        # 1 杯、一杯 100 ミリリットル、濃いめなら 100 ÷ 17 = 5.88... で 6.0 グラム
        self.assertEqual(coffee_dose(1, 100, "濃いめ")["グラム"], 6.0)

    # 試験名: 結果の単位と表示の形（辞書）を確かめる
    def test_returns_unit_and_shape(self):
        self.assertEqual(coffee_dose(2, 150, "普通"), {"グラム": 19.0, "単位": "グラム"})

    # 試験名: 杯数の範囲外や整数でない杯数は ValueError にする
    def test_rejects_bad_cups(self):
        with self.assertRaises(ValueError):
            coffee_dose(0, 150, "普通")
        with self.assertRaises(ValueError):
            coffee_dose(21, 150, "普通")
        with self.assertRaises(ValueError):
            coffee_dose(1.5, 150, "普通")

    # 試験名: 湯の量が 0 以下、濃さが不明な時は ValueError にする
    def test_rejects_bad_water_and_strength(self):
        with self.assertRaises(ValueError):
            coffee_dose(1, 0, "普通")
        with self.assertRaises(ValueError):
            coffee_dose(1, -10, "普通")
        with self.assertRaises(ValueError):
            coffee_dose(1, 150, "極濃")

    # 試験名: 数値でない湯の量は ValueError にする
    def test_rejects_non_numeric_water(self):
        with self.assertRaises(ValueError):
            coffee_dose(1, "150", "普通")
        with self.assertRaises(ValueError):
            coffee_dose(1, float("inf"), "普通")


if __name__ == "__main__":
    unittest.main()
