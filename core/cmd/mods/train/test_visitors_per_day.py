# visitors_per_day（U5420）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"展示会の一日の来場者数の計算、切り捨て、拒否する入力、結果の型と表示を試験する"}}
import unittest

from visitors_per_day import visitors_per_day


class VisitorsPerDayTest(unittest.TestCase):
    # {"責務":{"VisitorsPerDayTest":"visitors_per_day の計算結果・切り捨て・拒否する入力・表示を試験する"}}

    # 試験名: 代表的な値で一日の来場者数を求める
    def test_representative_values(self):
        # 10 人が 2 時間、一人 30 分の滞在なら 10 × 2 × 60 ÷ 30 = 40 人
        self.assertEqual(visitors_per_day(10, 30, 2), 40)
        # 100 人が 10 時間、一人 60 分なら 1000 人
        self.assertEqual(visitors_per_day(100, 60, 10), 1000)

    # 試験名: 小数は切り捨てる
    def test_truncates_fraction(self):
        # 7 人が 1 時間、一人 50 分なら 420 ÷ 50 = 8.4 で、切り捨てて 8 人
        self.assertEqual(visitors_per_day(7, 50, 1), 8)

    # 試験名: 開場の時間に小数を使える
    def test_accepts_fractional_hours(self):
        # 10 人が 1.5 時間、一人 60 分なら 900 ÷ 60 = 15 人
        self.assertEqual(visitors_per_day(10, 60, 1.5), 15)

    # 試験名: 範囲外、または負の値なら ValueError
    def test_rejects_out_of_range_and_negative(self):
        with self.assertRaises(ValueError):
            visitors_per_day(0, 30, 2)
        with self.assertRaises(ValueError):
            visitors_per_day(5001, 30, 2)
        with self.assertRaises(ValueError):
            visitors_per_day(10, 4, 2)
        with self.assertRaises(ValueError):
            visitors_per_day(10, 601, 2)
        with self.assertRaises(ValueError):
            visitors_per_day(10, 30, 0)
        with self.assertRaises(ValueError):
            visitors_per_day(10, 30, 25)
        with self.assertRaises(ValueError):
            visitors_per_day(-10, 30, 2)

    # 試験名: 型が合わない値・NaN・bool は ValueError
    def test_rejects_wrong_type(self):
        with self.assertRaises(ValueError):
            visitors_per_day(2.5, 30, 2)
        with self.assertRaises(ValueError):
            visitors_per_day(10, 30.0, 2)
        with self.assertRaises(ValueError):
            visitors_per_day(10, 30, float("nan"))
        with self.assertRaises(ValueError):
            visitors_per_day(True, 30, 2)
        with self.assertRaises(ValueError):
            visitors_per_day(10, 30, "2")

    # 試験名: 結果は整数で、単位（人）を付けて表示できる
    def test_result_type_and_display(self):
        result = visitors_per_day(10, 30, 2)
        self.assertIsInstance(result, int)
        self.assertEqual(f"{result} 人", "40 人")


if __name__ == "__main__":
    unittest.main()
