import unittest

from neo_clock_text import clock_text


class ClockTextTest(unittest.TestCase):
    # 正常系: 0 埋めの HH:MM 形式を確認する

    def test_pads_hour_and_minute(self):
        self.assertEqual(clock_text(9, 5), "09:05")
        self.assertEqual(clock_text(12, 30), "12:30")

    # 境界値: 各範囲の両端を確認する

    def test_minimum_and_maximum_values(self):
        self.assertEqual(clock_text(0, 0), "00:00")
        self.assertEqual(clock_text(23, 59), "23:59")

    def test_single_digit_edges(self):
        self.assertEqual(clock_text(0, 59), "00:59")
        self.assertEqual(clock_text(23, 0), "23:00")

    # 値エラー: 範囲外を拒否することを確認する

    def test_rejects_hour_out_of_range(self):
        for hour in [24, -1, 99]:
            with self.assertRaises(ValueError, msg=str(hour)):
                clock_text(hour, 0)

    def test_rejects_minute_out_of_range(self):
        for minute in [60, -1]:
            with self.assertRaises(ValueError, msg=str(minute)):
                clock_text(0, minute)

    # 型エラー: bool・float・str を拒否することを確認する

    def test_rejects_bool_as_number(self):
        with self.assertRaises(TypeError):
            clock_text(True, 0)
        with self.assertRaises(TypeError):
            clock_text(0, False)

    def test_rejects_float_and_str(self):
        with self.assertRaises(TypeError):
            clock_text(9.0, 0)
        with self.assertRaises(TypeError):
            clock_text(9, "5")
        with self.assertRaises(TypeError):
            clock_text(None, 5)


if __name__ == "__main__":
    unittest.main()
