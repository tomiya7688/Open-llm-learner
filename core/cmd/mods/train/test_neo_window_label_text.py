import unittest

from neo_window_label_text import neo_window_label_text as f


# 正常系と異常系を確かめる試験（時間帯の表示）
class TestNeoWindowLabelText(unittest.TestCase):
    def test_daytime_window(self):
        self.assertEqual(f(9, 17), "09:00〜17:00")

    def test_full_day_window(self):
        self.assertEqual(f(0, 23), "00:00〜23:00")

    def test_overnight_window(self):
        self.assertEqual(f(22, 6), "22:00〜06:00")

    def test_same_hour_window(self):
        self.assertEqual(f(5, 5), "05:00〜05:00")

    def test_single_digit_start_and_end_are_padded(self):
        self.assertEqual(f(1, 2), "01:00〜02:00")

    def test_two_digit_hours(self):
        self.assertEqual(f(12, 13), "12:00〜13:00")

    def test_midnight_end(self):
        self.assertEqual(f(23, 0), "23:00〜00:00")

    def test_both_zero(self):
        self.assertEqual(f(0, 0), "00:00〜00:00")

    def test_start_above_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            f(24, 1)

    def test_negative_start_raises_value_error(self):
        with self.assertRaises(ValueError):
            f(-1, 1)

    def test_end_above_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            f(1, 24)

    def test_negative_end_raises_value_error(self):
        with self.assertRaises(ValueError):
            f(1, -1)

    def test_bool_start_raises_type_error(self):
        with self.assertRaises(TypeError):
            f(True, 1)

    def test_float_end_raises_type_error(self):
        with self.assertRaises(TypeError):
            f(1, 1.0)

    def test_string_start_raises_type_error(self):
        with self.assertRaises(TypeError):
            f("9", 17)

    def test_none_start_raises_type_error(self):
        with self.assertRaises(TypeError):
            f(None, 5)


if __name__ == "__main__":
    unittest.main()
