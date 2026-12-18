import unittest

from neo_perplexity_text_u8428 import perplexity_text_u8428


class TestPerplexityTextNormal(unittest.TestCase):
    # 正常系: 損失から PPL の表示文字列を作る

    def test_zero_loss(self):
        self.assertEqual(perplexity_text_u8428(0.0), "PPL 1.00")

    def test_loss_one(self):
        self.assertEqual(perplexity_text_u8428(1.0), "PPL 2.72")

    def test_loss_two_point_five(self):
        self.assertEqual(perplexity_text_u8428(2.5), "PPL 12.18")

    def test_int_loss(self):
        self.assertEqual(perplexity_text_u8428(2), "PPL 7.39")

    def test_loss_three(self):
        self.assertEqual(perplexity_text_u8428(3), "PPL 20.09")

    def test_loss_ten(self):
        self.assertEqual(perplexity_text_u8428(10), "PPL 22026.47")

    def test_tiny_loss(self):
        self.assertEqual(perplexity_text_u8428(1e-9), "PPL 1.00")

    def test_prefix(self):
        self.assertTrue(perplexity_text_u8428(1.5).startswith("PPL "))

    def test_two_decimal_places(self):
        self.assertRegex(perplexity_text_u8428(0.7), r"^PPL \d+\.\d{2}$")


class TestPerplexityTextErrors(unittest.TestCase):
    # 異常系: 型違いは TypeError、範囲外は ValueError

    def test_negative_value_error(self):
        with self.assertRaises(ValueError):
            perplexity_text_u8428(-0.1)

    def test_negative_inf_value_error(self):
        with self.assertRaises(ValueError):
            perplexity_text_u8428(float("-inf"))

    def test_nan_value_error(self):
        with self.assertRaises(ValueError):
            perplexity_text_u8428(float("nan"))

    def test_inf_value_error(self):
        with self.assertRaises(ValueError):
            perplexity_text_u8428(float("inf"))

    def test_overflow_value_error(self):
        with self.assertRaises(ValueError):
            perplexity_text_u8428(1000)

    def test_bool_type_error(self):
        with self.assertRaises(TypeError):
            perplexity_text_u8428(True)

    def test_str_type_error(self):
        with self.assertRaises(TypeError):
            perplexity_text_u8428("1.0")

    def test_none_type_error(self):
        with self.assertRaises(TypeError):
            perplexity_text_u8428(None)


if __name__ == "__main__":
    unittest.main()
