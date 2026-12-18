import unittest

from neo_color_contrast_text import neo_color_contrast_text


class NeoColorContrastTextTest(unittest.TestCase):
    # 正常系: 小数 2 桁の表示を確認する

    def test_formats_two_decimals(self):
        self.assertEqual(neo_color_contrast_text(4.5), "4.50:1")

    def test_accepts_one_and_int(self):
        self.assertEqual(neo_color_contrast_text(1), "1.00:1")
        self.assertEqual(neo_color_contrast_text(21.0), "21.00:1")

    def test_rounds_to_two_decimals(self):
        self.assertEqual(neo_color_contrast_text(4.567), "4.57:1")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_below_one_or_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_color_contrast_text(0.99)
        with self.assertRaises(ValueError):
            neo_color_contrast_text(float("nan"))
        with self.assertRaises(ValueError):
            neo_color_contrast_text(float("inf"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_color_contrast_text(True)
        with self.assertRaises(TypeError):
            neo_color_contrast_text("4.5")


if __name__ == "__main__":
    unittest.main()
