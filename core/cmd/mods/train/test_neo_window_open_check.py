import unittest

from neo_window_open_check import window_open_check


class WindowOpenCheckTest(unittest.TestCase):
    # 正常系: 同日内の時間帯の判定を確認する

    def test_inside_same_day_window(self):
        self.assertTrue(window_open_check(10, 9, 17))

    def test_start_hour_is_included(self):
        self.assertTrue(window_open_check(9, 9, 17))

    def test_end_hour_is_excluded(self):
        self.assertFalse(window_open_check(17, 9, 17))

    def test_before_same_day_window(self):
        self.assertFalse(window_open_check(8, 9, 17))

    # 正常系: 日をまたぐ時間帯の判定を確認する

    def test_overnight_late_hour_is_inside(self):
        self.assertTrue(window_open_check(23, 22, 6))

    def test_overnight_early_hour_is_inside(self):
        self.assertTrue(window_open_check(3, 22, 6))

    def test_overnight_daytime_is_outside(self):
        self.assertFalse(window_open_check(12, 22, 6))

    def test_overnight_end_hour_is_excluded(self):
        self.assertFalse(window_open_check(6, 22, 6))

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_now_out_of_range(self):
        with self.assertRaises(ValueError):
            window_open_check(24, 9, 17)
        with self.assertRaises(ValueError):
            window_open_check(-1, 9, 17)

    def test_rejects_start_out_of_range(self):
        with self.assertRaises(ValueError):
            window_open_check(10, 24, 17)

    def test_rejects_end_out_of_range(self):
        with self.assertRaises(ValueError):
            window_open_check(10, 9, -1)

    def test_rejects_bool_now(self):
        with self.assertRaises(TypeError):
            window_open_check(True, 0, 23)

    def test_rejects_bool_end(self):
        with self.assertRaises(TypeError):
            window_open_check(10, 9, False)

    def test_rejects_float_start(self):
        with self.assertRaises(TypeError):
            window_open_check(10, 9.0, 17)

    def test_rejects_str_end(self):
        with self.assertRaises(TypeError):
            window_open_check(10, 9, "17")

    def test_rejects_none_now(self):
        with self.assertRaises(TypeError):
            window_open_check(None, 9, 17)
