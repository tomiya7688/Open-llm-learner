import unittest

from neo_token_rate_text import token_rate_text


class TokenRateTextTest(unittest.TestCase):
    # 正常系: 小数第1位の表示と単位の付与を確認する

    def test_typical_value(self):
        self.assertEqual(token_rate_text(12.3), "12.3 tok/s")

    def test_zero(self):
        self.assertEqual(token_rate_text(0), "0.0 tok/s")

    def test_int_value_gets_one_decimal(self):
        self.assertEqual(token_rate_text(12), "12.0 tok/s")

    def test_large_value(self):
        self.assertEqual(token_rate_text(1000), "1000.0 tok/s")

    def test_long_fraction_is_rounded(self):
        self.assertEqual(token_rate_text(3.14159), "3.1 tok/s")

    def test_rounds_up_to_next_integer(self):
        self.assertEqual(token_rate_text(99.96), "100.0 tok/s")

    def test_small_fraction(self):
        self.assertEqual(token_rate_text(0.5), "0.5 tok/s")

    def test_rounds_near_half(self):
        self.assertEqual(token_rate_text(45.67), "45.7 tok/s")

    # 異常系: 負の値・非有限値・型違いを確認する

    def test_negative_float_raises_value_error(self):
        with self.assertRaises(ValueError):
            token_rate_text(-0.1)

    def test_negative_int_raises_value_error(self):
        with self.assertRaises(ValueError):
            token_rate_text(-1)

    def test_nan_raises_value_error(self):
        with self.assertRaises(ValueError):
            token_rate_text(float("nan"))

    def test_inf_raises_value_error(self):
        with self.assertRaises(ValueError):
            token_rate_text(float("inf"))

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            token_rate_text("12")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            token_rate_text(None)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            token_rate_text(True)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            token_rate_text([1.0])


if __name__ == "__main__":
    unittest.main()
