"""paint_coverage の試験（U4625）。試験名: 面積と回数の積を一缶の面積で割り、切り上げる。"""
import unittest

from paint_coverage import paint_cans_needed


class TestPaintCoverage(unittest.TestCase):
    # 面積と回数の積を一缶の面積で割り、切り上げる
    def test_exact_multiple(self):
        # 10 m² を 2 回 = 20 m²、一缶 10 m² で 2 缶
        self.assertEqual(paint_cans_needed(10, 2, 10), 2)

    def test_partial_can_rounds_up(self):
        # 15 m² を 2 回 = 30 m²、一缶 8 m² で 3.75 → 4 缶
        self.assertEqual(paint_cans_needed(15, 2, 8), 4)

    def test_decimal_area_is_exact(self):
        # 0.3 m² を 1 回、一缶 0.1 m² で 3 缶（誤差で 4 缶にならない）
        self.assertEqual(paint_cans_needed(0.3, 1, 0.1), 3)

    def test_one_coat_small_area(self):
        self.assertEqual(paint_cans_needed(1, 1, 20), 1)

    def test_area_must_be_positive(self):
        with self.assertRaises(ValueError):
            paint_cans_needed(0, 1, 10)
        with self.assertRaises(ValueError):
            paint_cans_needed(-5, 1, 10)

    def test_coats_must_be_at_least_one_int(self):
        with self.assertRaises(ValueError):
            paint_cans_needed(10, 0, 10)
        with self.assertRaises(ValueError):
            paint_cans_needed(10, 1.5, 10)
        with self.assertRaises(ValueError):
            paint_cans_needed(10, True, 10)

    def test_can_area_must_be_positive_finite(self):
        with self.assertRaises(ValueError):
            paint_cans_needed(10, 1, 0)
        with self.assertRaises(ValueError):
            paint_cans_needed(10, 1, float("inf"))


if __name__ == "__main__":
    unittest.main()
