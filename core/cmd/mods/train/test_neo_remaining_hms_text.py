import unittest

from neo_remaining_hms_text import neo_remaining_hms_text


class NeoRemainingHmsTextTest(unittest.TestCase):
    # 正常系: 時・分・秒への分解と表示を確認する

    def test_zero_seconds(self):
        self.assertEqual(neo_remaining_hms_text(0), "残り 0:00:00")

    def test_under_one_minute(self):
        self.assertEqual(neo_remaining_hms_text(45), "残り 0:00:45")

    def test_exactly_one_minute(self):
        self.assertEqual(neo_remaining_hms_text(60), "残り 0:01:00")

    def test_exactly_one_hour(self):
        self.assertEqual(neo_remaining_hms_text(3600), "残り 1:00:00")

    def test_mixed_hours_minutes_seconds(self):
        self.assertEqual(neo_remaining_hms_text(3661), "残り 1:01:01")

    def test_last_second_of_day(self):
        self.assertEqual(neo_remaining_hms_text(86399), "残り 23:59:59")

    def test_hours_over_two_digits(self):
        self.assertEqual(neo_remaining_hms_text(360000), "残り 100:00:00")

    def test_fifty_nine_seconds(self):
        self.assertEqual(neo_remaining_hms_text(59), "残り 0:00:59")

    # 異常系: 範囲外と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_remaining_hms_text(-1)

    def test_rejects_large_negative(self):
        with self.assertRaises(ValueError):
            neo_remaining_hms_text(-100000)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            neo_remaining_hms_text(1.0)

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            neo_remaining_hms_text(True)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            neo_remaining_hms_text("60")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_remaining_hms_text(None)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            neo_remaining_hms_text([60])

    def test_rejects_fractional_float(self):
        with self.assertRaises(TypeError):
            neo_remaining_hms_text(0.5)


if __name__ == "__main__":
    unittest.main()
