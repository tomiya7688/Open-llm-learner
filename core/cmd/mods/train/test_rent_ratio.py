# rent_ratio（U4708）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"家賃の割合の計算、小数第一位への丸め、入力の検査を試験する"}}
import unittest

from rent_ratio import rent_ratio_percent


class RentRatioPercentTest(unittest.TestCase):
    # {"責務":{"RentRatioPercentTest":"rent_ratio_percent の計算結果と拒否する入力を試験する"}}

    # 試験名: 家賃を手取りで割り、百分率を小数第一位に丸める
    def test_divides_and_rounds_to_one_decimal(self):
        # 70000 円 ÷ 250000 円 = 28.0 %
        self.assertEqual(rent_ratio_percent(70000, 250000), 28.0)
        # 1 ÷ 3 = 33.33… % は 33.3 %
        self.assertEqual(rent_ratio_percent(1, 3), 33.3)
        # 2 ÷ 3 = 66.66… % は 66.7 %
        self.assertEqual(rent_ratio_percent(2, 3), 66.7)

    # 小数第二位が五の時は切り上げる（四捨五入）
    def test_half_rounds_up(self):
        # 1 ÷ 8 = 12.5 % は小数第一位で 12.5 のまま
        self.assertEqual(rent_ratio_percent(1, 8), 12.5)
        # 1 ÷ 16 = 6.25 % は小数第一位で 6.3 %
        self.assertEqual(rent_ratio_percent(1, 16), 6.3)

    # 家賃が 0 円なら割合は 0 %になる
    def test_zero_rent_gives_zero_percent(self):
        self.assertEqual(rent_ratio_percent(0, 200000), 0.0)

    # 手取りが 0 以下の時は拒否する
    def test_rejects_take_home_zero_or_less(self):
        with self.assertRaises(ValueError):
            rent_ratio_percent(70000, 0)
        with self.assertRaises(ValueError):
            rent_ratio_percent(70000, -1)

    # 家賃が負の数、または整数でない時は拒否する
    def test_rejects_negative_or_non_int_values(self):
        with self.assertRaises(ValueError):
            rent_ratio_percent(-1, 250000)
        with self.assertRaises(ValueError):
            rent_ratio_percent(70000.0, 250000)
        with self.assertRaises(ValueError):
            rent_ratio_percent(True, 250000)
