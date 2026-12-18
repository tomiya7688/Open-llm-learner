import unittest

from neo_clock_slot_check import clock_slot_text


class ClockSlotTextTest(unittest.TestCase):
    # 正常系: 範囲内の時と分が 0 埋めの HH:MM になることを確認する

    def test_midnight(self):
        self.assertEqual(clock_slot_text(0, 0), "00:00")

    def test_single_digit_hour_and_minute(self):
        self.assertEqual(clock_slot_text(9, 5), "09:05")

    def test_last_minute_of_day(self):
        self.assertEqual(clock_slot_text(23, 59), "23:59")

    def test_noon_half(self):
        self.assertEqual(clock_slot_text(12, 30), "12:30")

    def test_zero_hour_last_minute(self):
        self.assertEqual(clock_slot_text(0, 59), "00:59")

    def test_last_hour_zero_minute(self):
        self.assertEqual(clock_slot_text(23, 0), "23:00")

    def test_one_one(self):
        self.assertEqual(clock_slot_text(1, 1), "01:01")

    def test_ten_ten(self):
        self.assertEqual(clock_slot_text(10, 10), "10:10")

    # 異常系: 範囲外は ValueError、型違い（bool を含む）は TypeError とする

    def test_hour_24_is_rejected(self):
        with self.assertRaises(ValueError):
            clock_slot_text(24, 0)

    def test_negative_hour_is_rejected(self):
        with self.assertRaises(ValueError):
            clock_slot_text(-1, 0)

    def test_minute_60_is_rejected(self):
        with self.assertRaises(ValueError):
            clock_slot_text(0, 60)

    def test_negative_minute_is_rejected(self):
        with self.assertRaises(ValueError):
            clock_slot_text(0, -1)

    def test_bool_hour_raises_type_error(self):
        with self.assertRaises(TypeError):
            clock_slot_text(True, 0)

    def test_bool_minute_raises_type_error(self):
        with self.assertRaises(TypeError):
            clock_slot_text(0, False)

    def test_float_hour_raises_type_error(self):
        with self.assertRaises(TypeError):
            clock_slot_text(1.0, 0)

    def test_string_minute_raises_type_error(self):
        with self.assertRaises(TypeError):
            clock_slot_text(1, "0")


if __name__ == "__main__":
    unittest.main()
