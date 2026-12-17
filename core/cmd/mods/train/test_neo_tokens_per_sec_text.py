import unittest

from neo_tokens_per_sec_text import tokens_per_sec_text


class TokensPerSecTextTest(unittest.TestCase):
    # 正常系: 小数 1 桁の表示文を確認する

    def test_formats_one_decimal(self):
        self.assertEqual(tokens_per_sec_text(12.3), "毎秒 12.3 トークン")

    def test_integer_gets_one_decimal_place(self):
        self.assertEqual(tokens_per_sec_text(12), "毎秒 12.0 トークン")

    def test_zero_is_allowed(self):
        self.assertEqual(tokens_per_sec_text(0), "毎秒 0.0 トークン")

    # 境界値: .5 は切り上げ、大きな値も指数表記にしない

    def test_rounds_half_up(self):
        self.assertEqual(tokens_per_sec_text(0.25), "毎秒 0.3 トークン")
        self.assertEqual(tokens_per_sec_text(0.24), "毎秒 0.2 トークン")

    def test_large_int_has_no_exponent(self):
        self.assertEqual(tokens_per_sec_text(10 ** 20), "毎秒 100000000000000000000.0 トークン")

    # 値エラー系: 負の値、nan、inf は ValueError

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            tokens_per_sec_text(-0.1)

    def test_nan_and_inf_raise_value_error(self):
        for value in (float("nan"), float("inf")):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    tokens_per_sec_text(value)

    # 型エラー系: 数値以外（bool を含む）は TypeError

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            tokens_per_sec_text(True)

    def test_str_and_none_raise_type_error(self):
        for value in ("12.3", None):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    tokens_per_sec_text(value)


if __name__ == "__main__":
    unittest.main()
