import unittest

from neo_hour_in_window_check import neo_hour_in_window_check


class NeoHourInWindowCheckTest(unittest.TestCase):
    # 正常系: 日をまたがない時間帯に入るかを確認する（開始は含み、終了は含まない）

    def test_inside_same_day_window(self):
        self.assertTrue(neo_hour_in_window_check(10, 9, 17))

    def test_outside_same_day_window(self):
        self.assertFalse(neo_hour_in_window_check(8, 9, 17))
        self.assertFalse(neo_hour_in_window_check(20, 9, 17))

    # 範囲境界: 開始時は入り、終了時は入らない

    def test_window_edges(self):
        self.assertTrue(neo_hour_in_window_check(9, 9, 17))
        self.assertFalse(neo_hour_in_window_check(17, 9, 17))

    # 正常系: 終了が開始より小さい時は日をまたぐ

    def test_window_across_midnight(self):
        self.assertTrue(neo_hour_in_window_check(23, 22, 6))
        self.assertTrue(neo_hour_in_window_check(0, 22, 6))
        self.assertTrue(neo_hour_in_window_check(5, 22, 6))
        self.assertFalse(neo_hour_in_window_check(6, 22, 6))
        self.assertFalse(neo_hour_in_window_check(12, 22, 6))

    def test_same_start_and_end_is_empty(self):
        self.assertFalse(neo_hour_in_window_check(0, 5, 5))

    # 拒否系: 範囲外は ValueError、型違い（bool を含む）は TypeError になることを確認する

    def test_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_hour_in_window_check(24, 9, 17)
        with self.assertRaises(ValueError):
            neo_hour_in_window_check(10, -1, 17)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_hour_in_window_check(True, 9, 17)
        with self.assertRaises(TypeError):
            neo_hour_in_window_check(10, 9.0, 17)
        with self.assertRaises(TypeError):
            neo_hour_in_window_check(10, 9, False)


if __name__ == "__main__":
    unittest.main()
