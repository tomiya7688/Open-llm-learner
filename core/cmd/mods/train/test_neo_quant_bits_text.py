import unittest

from neo_quant_bits_text import quant_bits_text


class QuantBitsTextTest(unittest.TestCase):
    # 正常系: 対応済みのビット数が表示文字列になることを確認する

    def test_two_bits(self):
        self.assertEqual(quant_bits_text(2), "2 ビット量子化")

    def test_four_bits(self):
        self.assertEqual(quant_bits_text(4), "4 ビット量子化")

    def test_eight_bits(self):
        self.assertEqual(quant_bits_text(8), "8 ビット量子化")

    def test_sixteen_bits(self):
        self.assertEqual(quant_bits_text(16), "16 ビット量子化")

    def test_returns_str(self):
        self.assertIsInstance(quant_bits_text(4), str)

    def test_contains_bit_count(self):
        self.assertIn("8", quant_bits_text(8))

    def test_suffix_is_fixed(self):
        self.assertTrue(quant_bits_text(2).endswith(" ビット量子化"))

    def test_no_extra_spaces(self):
        self.assertEqual(quant_bits_text(16).count(" "), 1)

    # 拒否系: 未知の値と型違いを確認する

    def test_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            quant_bits_text(0)

    def test_three_raises_value_error(self):
        with self.assertRaises(ValueError):
            quant_bits_text(3)

    def test_thirty_two_raises_value_error(self):
        with self.assertRaises(ValueError):
            quant_bits_text(32)

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            quant_bits_text(-4)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            quant_bits_text(True)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            quant_bits_text(4.0)

    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            quant_bits_text("4")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            quant_bits_text(None)


if __name__ == "__main__":
    unittest.main()
