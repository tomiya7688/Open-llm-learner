import unittest

from neo_speed_ratio_text import speed_ratio_text


class SpeedRatioTextTest(unittest.TestCase):
    # 正常系: 末尾の 0 を落とした表示を確認する

    def test_shows_ratio_without_trailing_zeros(self):
        self.assertEqual(speed_ratio_text(1.5), "基準の 1.5 倍")
        self.assertEqual(speed_ratio_text(0.75), "基準の 0.75 倍")

    def test_integer_ratio_has_no_decimal_point(self):
        self.assertEqual(speed_ratio_text(2), "基準の 2 倍")
        self.assertEqual(speed_ratio_text(2.0), "基準の 2 倍")

    # 境界値: 小数2桁の丸めと最小値を確認する

    def test_rounds_to_two_decimals(self):
        self.assertEqual(speed_ratio_text(1.234), "基準の 1.23 倍")
        self.assertEqual(speed_ratio_text(1.236), "基準の 1.24 倍")

    def test_carries_into_whole_part(self):
        self.assertEqual(speed_ratio_text(0.999), "基準の 1 倍")

    def test_tiny_ratio_is_raised_to_minimum(self):
        self.assertEqual(speed_ratio_text(0.001), "基準の 0.01 倍")
        self.assertEqual(speed_ratio_text(0.004), "基準の 0.01 倍")

    # 拒否系: 型違いと範囲外を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            speed_ratio_text(True)
        with self.assertRaises(TypeError):
            speed_ratio_text("1.5")

    def test_rejects_zero_negative_or_nonfinite(self):
        with self.assertRaises(ValueError):
            speed_ratio_text(0)
        with self.assertRaises(ValueError):
            speed_ratio_text(-1.0)
        with self.assertRaises(ValueError):
            speed_ratio_text(float("inf"))


if __name__ == "__main__":
    unittest.main()
