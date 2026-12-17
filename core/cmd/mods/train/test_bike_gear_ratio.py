# bike_gear_ratio（U5512）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"自転車のギア比の計算と、拒否する入力を試験する"}}
import unittest

from bike_gear_ratio import bike_gear_ratio


class BikeGearRatioTest(unittest.TestCase):
    # {"責務":{"BikeGearRatioTest":"bike_gear_ratio の比の値と拒否する入力を試験する"}}

    # 試験名: 前の歯数を後ろの歯数で割り、小数第二位に四捨五入する
    def test_ratio_rounded_to_two_decimals(self):
        # 50 ÷ 17 は 2.941… なので 2.94
        self.assertEqual(bike_gear_ratio(50, 17), 2.94)
        # 40 ÷ 40 は 1.0
        self.assertEqual(bike_gear_ratio(40, 40), 1.0)
        # 1 ÷ 8 は 0.125 で、ちょうど半分の位は切り上げて 0.13
        self.assertEqual(bike_gear_ratio(1, 8), 0.13)

    # 試験名: 負の値・0・範囲外・整数でない入力は ValueError
    def test_out_of_range_or_invalid_raises(self):
        # 0 と負の値
        with self.assertRaises(ValueError):
            bike_gear_ratio(0, 10)
        with self.assertRaises(ValueError):
            bike_gear_ratio(44, -1)
        # 60 を超える値
        with self.assertRaises(ValueError):
            bike_gear_ratio(61, 12)
        # 小数と bool は整数として扱わない
        with self.assertRaises(ValueError):
            bike_gear_ratio(44.5, 12)
        with self.assertRaises(ValueError):
            bike_gear_ratio(True, 12)

    # 試験名: 結果は実数（float）で、小数第二位までの値になる
    def test_result_is_float_with_two_decimals(self):
        # 戻り値の型は float で、表示は小数第二位まで
        ratio = bike_gear_ratio(52, 13)
        self.assertIsInstance(ratio, float)
        self.assertEqual(round(ratio, 2), ratio)
        self.assertEqual(ratio, 4.0)


if __name__ == "__main__":
    unittest.main()
