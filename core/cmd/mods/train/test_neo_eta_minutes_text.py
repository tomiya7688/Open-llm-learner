import unittest

from neo_eta_minutes_text import eta_minutes_text


class EtaMinutesTextTest(unittest.TestCase):
    # 正常系: 分のみ・時間と分・境界の表示を確認する

    def test_zero_minutes(self):
        self.assertEqual(eta_minutes_text(0), "約0分")

    def test_twelve_minutes(self):
        self.assertEqual(eta_minutes_text(12), "約12分")

    def test_fifty_nine_minutes_stays_in_minutes(self):
        self.assertEqual(eta_minutes_text(59), "約59分")

    def test_sixty_minutes_is_one_hour(self):
        self.assertEqual(eta_minutes_text(60), "1時間")

    def test_hour_and_minutes(self):
        self.assertEqual(eta_minutes_text(65), "1時間5分")

    def test_whole_hours(self):
        self.assertEqual(eta_minutes_text(120), "2時間")

    def test_hours_with_remainder(self):
        self.assertEqual(eta_minutes_text(125), "2時間5分")

    def test_last_minute_of_day(self):
        self.assertEqual(eta_minutes_text(1439), "23時間59分")

    # 拒否系: 負の値と型違いを確認する

    def test_negative_one_is_value_error(self):
        with self.assertRaises(ValueError):
            eta_minutes_text(-1)

    def test_negative_hour_is_value_error(self):
        with self.assertRaises(ValueError):
            eta_minutes_text(-60)

    def test_float_is_type_error(self):
        with self.assertRaises(TypeError):
            eta_minutes_text(12.0)

    def test_fractional_float_is_type_error(self):
        with self.assertRaises(TypeError):
            eta_minutes_text(1.5)

    def test_bool_true_is_type_error(self):
        with self.assertRaises(TypeError):
            eta_minutes_text(True)

    def test_bool_false_is_type_error(self):
        with self.assertRaises(TypeError):
            eta_minutes_text(False)

    def test_string_is_type_error(self):
        with self.assertRaises(TypeError):
            eta_minutes_text("12")

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            eta_minutes_text(None)


if __name__ == "__main__":
    unittest.main()
