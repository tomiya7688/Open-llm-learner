import unittest

from neo_grad_norm_text import grad_norm_line


class GradNormLineTest(unittest.TestCase):
    # 正常系: 小数第3位の表示を確認する

    def test_shows_three_decimals(self):
        self.assertEqual(grad_norm_line(0.1234), "勾配 0.123")

    def test_zero_is_shown(self):
        self.assertEqual(grad_norm_line(0.0), "勾配 0.000")

    def test_integer_input_is_shown(self):
        self.assertEqual(grad_norm_line(2), "勾配 2.000")

    def test_one_is_shown(self):
        self.assertEqual(grad_norm_line(1.0), "勾配 1.000")

    def test_rounds_to_third_decimal(self):
        self.assertEqual(grad_norm_line(3.14159), "勾配 3.142")

    def test_half_value(self):
        self.assertEqual(grad_norm_line(0.5), "勾配 0.500")

    def test_large_value(self):
        self.assertEqual(grad_norm_line(100.0), "勾配 100.000")

    def test_small_value_rounds_to_zero(self):
        self.assertEqual(grad_norm_line(1e-4), "勾配 0.000")

    # 拒否系: 負・非有限・型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            grad_norm_line(-0.001)

    def test_rejects_negative_integer(self):
        with self.assertRaises(ValueError):
            grad_norm_line(-1)

    def test_rejects_infinity(self):
        with self.assertRaises(ValueError):
            grad_norm_line(float("inf"))

    def test_rejects_nan(self):
        with self.assertRaises(ValueError):
            grad_norm_line(float("nan"))

    def test_rejects_bool_true(self):
        with self.assertRaises(TypeError):
            grad_norm_line(True)

    def test_rejects_bool_false(self):
        with self.assertRaises(TypeError):
            grad_norm_line(False)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            grad_norm_line("0.5")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            grad_norm_line(None)


if __name__ == "__main__":
    unittest.main()
