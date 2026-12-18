import unittest

from neo_lr_fixed_text import neo_lr_fixed_text


class NeoLrFixedTextTest(unittest.TestCase):
    # 正常系: 小数 6 桁の整形を確認する

    def test_formats_small_lr_with_six_decimals(self):
        self.assertEqual(neo_lr_fixed_text(0.0001), "学習率 0.000100")

    def test_formats_typical_lr(self):
        self.assertEqual(neo_lr_fixed_text(0.001), "学習率 0.001000")

    def test_formats_lr_with_more_digits_rounded(self):
        self.assertEqual(neo_lr_fixed_text(0.1234567), "学習率 0.123457")

    def test_formats_int_lr(self):
        self.assertEqual(neo_lr_fixed_text(1), "学習率 1.000000")

    def test_formats_large_lr(self):
        self.assertEqual(neo_lr_fixed_text(2.5), "学習率 2.500000")

    def test_formats_tiny_lr_as_zero_digits(self):
        self.assertEqual(neo_lr_fixed_text(1e-9), "学習率 0.000000")

    def test_returns_str(self):
        self.assertIsInstance(neo_lr_fixed_text(0.5), str)

    def test_same_input_same_output(self):
        self.assertEqual(neo_lr_fixed_text(0.01), neo_lr_fixed_text(0.01))

    # 異常系: 範囲外と型違いを確認する

    def test_rejects_zero(self):
        with self.assertRaises(ValueError):
            neo_lr_fixed_text(0.0)

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_lr_fixed_text(-0.001)

    def test_rejects_nan(self):
        with self.assertRaises(ValueError):
            neo_lr_fixed_text(float("nan"))

    def test_rejects_inf(self):
        with self.assertRaises(ValueError):
            neo_lr_fixed_text(float("inf"))

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            neo_lr_fixed_text(True)

    def test_rejects_str(self):
        with self.assertRaises(TypeError):
            neo_lr_fixed_text("0.1")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_lr_fixed_text(None)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            neo_lr_fixed_text([0.1])


if __name__ == "__main__":
    unittest.main()
