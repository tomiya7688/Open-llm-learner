import unittest

from neo_image_ratio_check import check_image_ratio


OK = {"ok": True, "problems": []}
NG = {"ok": False, "problems": ["縦横比が範囲外"]}


class ImageRatioCheckTest(unittest.TestCase):
    # 正常系: 範囲内と境界の縦横比が ok になることを確認する

    def test_square_is_ok(self):
        self.assertEqual(check_image_ratio(1000, 1000), OK)

    def test_one_by_one_is_ok(self):
        self.assertEqual(check_image_ratio(1, 1), OK)

    def test_exact_lower_bound_is_ok(self):
        self.assertEqual(check_image_ratio(1, 4), OK)

    def test_exact_upper_bound_is_ok(self):
        self.assertEqual(check_image_ratio(4, 1), OK)

    def test_widescreen_is_ok(self):
        self.assertEqual(check_image_ratio(1920, 1080), OK)

    def test_portrait_is_ok(self):
        self.assertEqual(check_image_ratio(1080, 1920), OK)

    def test_moderate_portrait_is_ok(self):
        self.assertEqual(check_image_ratio(3, 10), OK)

    def test_scaled_bounds_are_ok(self):
        self.assertEqual(check_image_ratio(100, 400), OK)

    # 拒否系: 範囲外・寸法違反・型違いを確認する

    def test_too_tall_is_out_of_range(self):
        self.assertEqual(check_image_ratio(1, 5), NG)

    def test_too_wide_is_out_of_range(self):
        self.assertEqual(check_image_ratio(5, 1), NG)

    def test_extremely_tall_is_out_of_range(self):
        self.assertEqual(check_image_ratio(1, 1000), NG)

    def test_just_below_lower_bound_is_out_of_range(self):
        self.assertEqual(check_image_ratio(2, 9), NG)

    def test_zero_width_is_value_error(self):
        with self.assertRaises(ValueError):
            check_image_ratio(0, 10)

    def test_zero_height_is_value_error(self):
        with self.assertRaises(ValueError):
            check_image_ratio(10, 0)

    def test_negative_width_is_value_error(self):
        with self.assertRaises(ValueError):
            check_image_ratio(-1, 4)

    def test_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            check_image_ratio(True, 1)

    def test_float_is_type_error(self):
        with self.assertRaises(TypeError):
            check_image_ratio(10.0, 10)

    def test_string_is_type_error(self):
        with self.assertRaises(TypeError):
            check_image_ratio("10", 10)


if __name__ == "__main__":
    unittest.main()
