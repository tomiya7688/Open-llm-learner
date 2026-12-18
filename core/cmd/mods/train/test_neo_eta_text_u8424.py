import unittest

from neo_eta_text_u8424 import neo_eta_text_u8424


class NeoEtaTextU8424Test(unittest.TestCase):
    # 正常系: 時間の表示と切捨て、1 分未満の表示を確認する

    def test_no_remaining_steps_is_under_one_minute(self):
        self.assertEqual(neo_eta_text_u8424(1.0, 0), "約 1分未満")

    def test_under_sixty_seconds_is_under_one_minute(self):
        self.assertEqual(neo_eta_text_u8424(1.0, 59), "約 1分未満")

    def test_half_second_steps_under_one_minute(self):
        self.assertEqual(neo_eta_text_u8424(0.5, 119), "約 1分未満")

    def test_exactly_one_minute(self):
        self.assertEqual(neo_eta_text_u8424(1.0, 60), "約 0時間 1分")

    def test_minutes_are_truncated(self):
        self.assertEqual(neo_eta_text_u8424(1.0, 119), "約 0時間 1分")

    def test_hours_and_minutes(self):
        self.assertEqual(neo_eta_text_u8424(2.5, 5000), "約 3時間 28分")

    def test_exact_two_hours(self):
        self.assertEqual(neo_eta_text_u8424(1.0, 7200), "約 2時間 0分")

    def test_int_seconds_are_accepted(self):
        self.assertEqual(neo_eta_text_u8424(60, 2), "約 0時間 2分")

    # 異常系: 型違いと範囲外を確認する

    def test_rejects_zero_seconds(self):
        with self.assertRaises(ValueError):
            neo_eta_text_u8424(0.0, 10)

    def test_rejects_negative_seconds(self):
        with self.assertRaises(ValueError):
            neo_eta_text_u8424(-1.0, 10)

    def test_rejects_infinite_seconds(self):
        with self.assertRaises(ValueError):
            neo_eta_text_u8424(float("inf"), 10)

    def test_rejects_negative_remaining(self):
        with self.assertRaises(ValueError):
            neo_eta_text_u8424(1.0, -1)

    def test_rejects_float_remaining(self):
        with self.assertRaises(TypeError):
            neo_eta_text_u8424(1.0, 1.0)

    def test_rejects_bool_seconds(self):
        with self.assertRaises(TypeError):
            neo_eta_text_u8424(True, 1)

    def test_rejects_bool_remaining(self):
        with self.assertRaises(TypeError):
            neo_eta_text_u8424(1.0, True)

    def test_rejects_string_seconds(self):
        with self.assertRaises(TypeError):
            neo_eta_text_u8424("1.0", 1)


if __name__ == "__main__":
    unittest.main()
