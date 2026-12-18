import unittest

from neo_sleep_window_check import neo_sleep_window_check


class NeoSleepWindowCheckTest(unittest.TestCase):
    # 正常系: 同じ日の時間帯と日をまたぐ時間帯の判定を確認する

    def test_inside_same_day_window_is_blocked(self):
        result = neo_sleep_window_check(9, 17, 12)
        self.assertEqual(result, {"ok": False, "problems": ["停止時間帯"]})

    def test_outside_same_day_window_is_ok(self):
        self.assertEqual(neo_sleep_window_check(9, 17, 20), {"ok": True, "problems": []})

    def test_end_hour_is_not_included(self):
        self.assertTrue(neo_sleep_window_check(9, 17, 17)["ok"])
        self.assertFalse(neo_sleep_window_check(9, 17, 9)["ok"])

    def test_window_across_midnight(self):
        self.assertFalse(neo_sleep_window_check(22, 6, 23)["ok"])
        self.assertFalse(neo_sleep_window_check(22, 6, 0)["ok"])
        self.assertFalse(neo_sleep_window_check(22, 6, 5)["ok"])
        self.assertTrue(neo_sleep_window_check(22, 6, 6)["ok"])
        self.assertTrue(neo_sleep_window_check(22, 6, 12)["ok"])

    # 拒否系: 範囲外、同一時刻、型違いを確認する

    def test_same_start_and_end_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_sleep_window_check(5, 5, 5)

    def test_out_of_range_hours_are_value_error(self):
        with self.assertRaises(ValueError):
            neo_sleep_window_check(-1, 6, 3)
        with self.assertRaises(ValueError):
            neo_sleep_window_check(1, 24, 3)
        with self.assertRaises(ValueError):
            neo_sleep_window_check(1, 6, 30)

    def test_bool_and_wrong_types_are_type_error(self):
        with self.assertRaises(TypeError):
            neo_sleep_window_check(True, 6, 3)
        with self.assertRaises(TypeError):
            neo_sleep_window_check(1, 6.0, 3)
        with self.assertRaises(TypeError):
            neo_sleep_window_check(1, 6, "3")


if __name__ == "__main__":
    unittest.main()
