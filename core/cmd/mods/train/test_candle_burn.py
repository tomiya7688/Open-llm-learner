# candle_burn（U4619）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"ろうそくの燃焼時間の計算と、拒否する入力を試験する"}}
import unittest

from candle_burn import candle_burn_hours


class CandleBurnHoursTest(unittest.TestCase):
    # {"責務":{"CandleBurnHoursTest":"candle_burn_hours の計算結果と拒否する入力を試験する"}}

    # 試験名: 長さを一時間の減りで割る
    def test_length_divided_by_burn_rate(self):
        self.assertEqual(candle_burn_hours(10, 2), 5.0)
        self.assertEqual(candle_burn_hours(10, 4), 2.5)
        # 10 ÷ 3 = 3.333… は小数第一位で 3.3
        self.assertEqual(candle_burn_hours(10, 3), 3.3)

    # 小数第二位が 5 のときは切り上げる（1.05 は 1.1）
    def test_rounds_half_up_to_one_decimal(self):
        self.assertEqual(candle_burn_hours(1.05, 1), 1.1)

    # 長さが 0 の時は燃焼時間も 0 になる
    def test_zero_length_gives_zero(self):
        self.assertEqual(candle_burn_hours(0, 2), 0.0)

    # 一時間に減る長さが 0 以下の時は拒否する
    def test_rejects_non_positive_burn_rate(self):
        with self.assertRaises(ValueError):
            candle_burn_hours(10, 0)
        with self.assertRaises(ValueError):
            candle_burn_hours(10, -1)

    # 長さが負、数値でない、または真偽値の時は拒否する
    def test_rejects_bad_length(self):
        with self.assertRaises(ValueError):
            candle_burn_hours(-1, 2)
        with self.assertRaises(ValueError):
            candle_burn_hours("10", 2)
        with self.assertRaises(ValueError):
            candle_burn_hours(True, 2)
        with self.assertRaises(ValueError):
            candle_burn_hours(float("inf"), 2)


if __name__ == "__main__":
    unittest.main()
