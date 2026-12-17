import unittest

from neo_time_window_label import neo_time_window_label


class NeoTimeWindowLabelTest(unittest.TestCase):
    # 正常系: 時間帯の表示文字列を確認する

    def test_example_window(self):
        self.assertEqual(neo_time_window_label(2, 6), "02:00〜06:00")

    def test_single_digit_hours_are_zero_padded(self):
        self.assertEqual(neo_time_window_label(0, 9), "00:00〜09:00")

    def test_two_digit_hours(self):
        self.assertEqual(neo_time_window_label(13, 23), "13:00〜23:00")

    def test_full_day_bounds(self):
        self.assertEqual(neo_time_window_label(0, 23), "00:00〜23:00")

    def test_same_start_and_end_is_allowed(self):
        self.assertEqual(neo_time_window_label(5, 5), "05:00〜05:00")

    def test_returns_str(self):
        self.assertIsInstance(neo_time_window_label(1, 2), str)

    def test_separator_is_wave_dash(self):
        self.assertIn("〜", neo_time_window_label(1, 2))

    def test_minutes_are_always_zero(self):
        self.assertTrue(neo_time_window_label(7, 8).endswith("08:00"))

    # 異常系: 範囲外と型違いを確認する

    def test_negative_start_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_time_window_label(-1, 6)

    def test_start_above_23_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_time_window_label(24, 6)

    def test_end_above_23_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_time_window_label(2, 24)

    def test_negative_end_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_time_window_label(2, -1)

    def test_float_start_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_time_window_label(2.0, 6)

    def test_float_end_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_time_window_label(2, 6.0)

    def test_bool_start_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_time_window_label(True, 6)

    def test_bool_end_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_time_window_label(2, False)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_time_window_label(None, 6)

    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_time_window_label("2", 6)


if __name__ == "__main__":
    unittest.main()
