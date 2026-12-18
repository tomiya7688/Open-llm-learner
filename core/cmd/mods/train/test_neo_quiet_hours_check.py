import unittest

from neo_quiet_hours_check import neo_quiet_hours_check as f


# 正常系と異常系を確かめる試験（静かな時間帯の判定）
class TestNeoQuietHoursCheck(unittest.TestCase):
    def test_overnight_window_start_hour_is_inside(self):
        self.assertTrue(f(22, 22, 6))

    def test_overnight_window_early_morning_is_inside(self):
        self.assertTrue(f(3, 22, 6))

    def test_overnight_window_end_hour_is_outside(self):
        self.assertFalse(f(6, 22, 6))

    def test_overnight_window_midday_is_outside(self):
        self.assertFalse(f(12, 22, 6))

    def test_daytime_window_start_hour_is_inside(self):
        self.assertTrue(f(9, 9, 17))

    def test_daytime_window_middle_is_inside(self):
        self.assertTrue(f(10, 9, 17))

    def test_daytime_window_end_hour_is_outside(self):
        self.assertFalse(f(17, 9, 17))

    def test_daytime_window_before_start_is_outside(self):
        self.assertFalse(f(5, 1, 4))

    def test_full_day_window_from_midnight(self):
        self.assertTrue(f(0, 0, 23))

    def test_same_start_and_end_is_never_inside(self):
        self.assertFalse(f(9, 9, 9))

    def test_hour_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            f(24, 0, 1)

    def test_negative_start_raises_value_error(self):
        with self.assertRaises(ValueError):
            f(1, -1, 5)

    def test_end_above_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            f(0, 0, 24)

    def test_negative_hour_raises_value_error(self):
        with self.assertRaises(ValueError):
            f(-1, 0, 5)

    def test_bool_hour_raises_type_error(self):
        with self.assertRaises(TypeError):
            f(True, 0, 5)

    def test_float_hour_raises_type_error(self):
        with self.assertRaises(TypeError):
            f(1.0, 0, 5)

    def test_string_start_raises_type_error(self):
        with self.assertRaises(TypeError):
            f(1, "0", 5)

    def test_none_end_raises_type_error(self):
        with self.assertRaises(TypeError):
            f(1, 0, None)


if __name__ == "__main__":
    unittest.main()
