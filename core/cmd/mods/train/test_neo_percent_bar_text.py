import unittest

from neo_percent_bar_text import percent_bar_text


class PercentBarTextTest(unittest.TestCase):
    # 正常系: 割合に応じて「#」と「-」が切捨てで分かれることを確認する

    def test_zero_percent_is_all_dash(self):
        self.assertEqual(percent_bar_text(0, 10), "----------")

    def test_full_percent_is_all_hash(self):
        self.assertEqual(percent_bar_text(100, 10), "##########")

    def test_half_percent(self):
        self.assertEqual(percent_bar_text(50, 10), "#####-----")

    def test_floor_is_used(self):
        # 33% × 10 = 3.3 は 3 個に切捨て
        self.assertEqual(percent_bar_text(33, 10), "###-------")

    def test_rounding_down_at_point_nine(self):
        # 19% × 10 = 1.9 は 1 個
        self.assertEqual(percent_bar_text(19, 10), "#---------")

    def test_width_one_full(self):
        self.assertEqual(percent_bar_text(100, 1), "#")

    def test_width_one_zero(self):
        self.assertEqual(percent_bar_text(0, 1), "-")

    def test_width_fifty_max(self):
        self.assertEqual(percent_bar_text(100, 50), "#" * 50)

    # 異常系: 範囲外は ValueError、型違い（bool を含む）は TypeError を確認する

    def test_negative_percent_is_value_error(self):
        with self.assertRaises(ValueError):
            percent_bar_text(-1, 10)

    def test_over_hundred_percent_is_value_error(self):
        with self.assertRaises(ValueError):
            percent_bar_text(101, 10)

    def test_zero_width_is_value_error(self):
        with self.assertRaises(ValueError):
            percent_bar_text(50, 0)

    def test_width_over_fifty_is_value_error(self):
        with self.assertRaises(ValueError):
            percent_bar_text(50, 51)

    def test_bool_percent_is_type_error(self):
        with self.assertRaises(TypeError):
            percent_bar_text(True, 10)

    def test_bool_width_is_type_error(self):
        with self.assertRaises(TypeError):
            percent_bar_text(50, True)

    def test_float_percent_is_type_error(self):
        with self.assertRaises(TypeError):
            percent_bar_text(50.0, 10)

    def test_str_width_is_type_error(self):
        with self.assertRaises(TypeError):
            percent_bar_text(50, "10")


if __name__ == "__main__":
    unittest.main()
