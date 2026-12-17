# battery_life_days（U5324）の試験。代表的な値・範囲外の入力・表示の形を確かめる。
import unittest

from battery_life_days import battery_life_days, format_days


class BatteryLifeDaysTest(unittest.TestCase):
    # 代表的な値で、容量 × 0.8 ÷ 消費電流 ÷ 使用時間を小数第一位で切り捨てた値になるかを確かめる
    def test_representative_values(self):
        # 2000 × 0.8 ÷ 100 ÷ 8 = 2.0
        self.assertEqual(battery_life_days(2000, 100, 8), 2.0)
        # 3000 × 0.8 ÷ 150 ÷ 5 = 3.2
        self.assertEqual(battery_life_days(3000, 150, 5), 3.2)
        # 1000 × 0.8 ÷ 300 ÷ 8 = 0.333… → 切り捨てて 0.3
        self.assertEqual(battery_life_days(1000, 300, 8), 0.3)
        # 1150 × 0.8 ÷ 100 ÷ 10 = 0.92 → 切り捨てて 0.9（四捨五入なら 0.9 だが、下の例で切り捨てを確かめる）
        self.assertEqual(battery_life_days(1150, 100, 10), 0.9)
        # 1000 × 0.8 ÷ 100 ÷ 10 = 0.8 ちょうど（浮動小数の誤差で 0.7 にならない）
        self.assertEqual(battery_life_days(1000, 100, 10), 0.8)

    # 容量・消費電流・使用時間の範囲外、数値でない入力は ValueError
    def test_out_of_range_or_invalid_raises(self):
        for capacity, current, hours in [
            (0, 100, 8),
            (-2000, 100, 8),
            (2000, 0.5, 8),
            (2000, 100, 0),
            (2000, 100, 24.5),
            (2000, 100, -1),
        ]:
            with self.subTest(capacity=capacity, current=current, hours=hours):
                with self.assertRaises(ValueError):
                    battery_life_days(capacity, current, hours)
        for capacity, current, hours in [(None, 100, 8), (2000, "100", 8), (2000, 100, True)]:
            with self.subTest(capacity=capacity, current=current, hours=hours):
                with self.assertRaises(ValueError):
                    battery_life_days(capacity, current, hours)

    # 結果は小数の数値で、表示は小数第一位・「日」を付けた文字列になる
    def test_result_type_and_display(self):
        days = battery_life_days(3000, 150, 5)
        self.assertIsInstance(days, float)
        self.assertEqual(format_days(days), "3.2日")
        self.assertEqual(format_days(battery_life_days(2000, 100, 8)), "2.0日")
        with self.assertRaises(ValueError):
            format_days("3.2")


if __name__ == "__main__":
    unittest.main()
