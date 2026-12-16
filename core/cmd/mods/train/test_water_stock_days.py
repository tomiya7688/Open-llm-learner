"""water_stock_days の試験（U4624）。試験名: 備蓄の量を人数と一人一日の量の積で割り、切り捨てる。"""
import unittest

from water_stock_days import water_stock_days


class TestWaterStockDays(unittest.TestCase):
    # 備蓄の量を人数と一人一日の量の積で割り、切り捨てる
    def test_exact_division(self):
        # 3 人 × 3 L = 9 L を日割り、備蓄 90 L は 10 日
        self.assertEqual(water_stock_days(3, 3, 90), 10)

    def test_floor_drops_fraction(self):
        # 2 人 × 3 L = 6 L/日、備蓄 20 L は 3.33… 日で 3 日
        self.assertEqual(water_stock_days(2, 3, 20), 3)

    def test_decimal_amounts_are_exact(self):
        # 0.1 の誤差で 2 日にならず、1 日分未満は 0 日
        self.assertEqual(water_stock_days(1, 0.1, 0.3), 3)
        self.assertEqual(water_stock_days(1, 2.0, 1.9), 0)

    def test_zero_stock_is_zero_days(self):
        self.assertEqual(water_stock_days(1, 3, 0), 0)

    def test_people_below_one_rejected(self):
        with self.assertRaises(ValueError):
            water_stock_days(0, 3, 10)
        with self.assertRaises(ValueError):
            water_stock_days(-1, 3, 10)

    def test_people_must_be_int(self):
        with self.assertRaises(ValueError):
            water_stock_days(2.0, 3, 10)
        with self.assertRaises(ValueError):
            water_stock_days(True, 3, 10)

    def test_per_day_must_be_positive(self):
        with self.assertRaises(ValueError):
            water_stock_days(2, 0, 10)

    def test_stock_must_not_be_negative(self):
        with self.assertRaises(ValueError):
            water_stock_days(2, 3, -1)
        with self.assertRaises(ValueError):
            water_stock_days(2, 3, float("nan"))


if __name__ == "__main__":
    unittest.main()
