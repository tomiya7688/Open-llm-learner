import unittest

from neo_charge_window_text import neo_charge_window_text


class NeoChargeWindowTextTest(unittest.TestCase):
    # 正常系: 2 桁の時刻表示と日をまたぐ時間帯を確認する

    def test_formats_two_digit_hours(self):
        self.assertEqual(neo_charge_window_text(1, 6), "01:00〜06:00")

    def test_formats_window_across_midnight(self):
        self.assertEqual(neo_charge_window_text(22, 6), "22:00〜06:00")

    def test_formats_boundary_hours(self):
        self.assertEqual(neo_charge_window_text(0, 23), "00:00〜23:00")

    # 拒否系: 範囲外と型違いを確認する

    def test_out_of_range_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_charge_window_text(-1, 6)
        with self.assertRaises(ValueError):
            neo_charge_window_text(1, 24)

    def test_bool_and_wrong_types_are_type_error(self):
        with self.assertRaises(TypeError):
            neo_charge_window_text(True, 6)
        with self.assertRaises(TypeError):
            neo_charge_window_text(1, 6.0)


if __name__ == "__main__":
    unittest.main()
