import unittest

from neo_data_token_count_text import neo_data_token_count_text


class NeoDataTokenCountTextTest(unittest.TestCase):
    # 正常系: 千未満は整数のまま

    def test_zero(self):
        self.assertEqual(neo_data_token_count_text(0), "0 トークン")

    def test_just_below_thousand(self):
        self.assertEqual(neo_data_token_count_text(999), "999 トークン")

    # 千以上は小数第1位（切り捨て）の千単位

    def test_exact_thousand(self):
        self.assertEqual(neo_data_token_count_text(1000), "1.0 千トークン")

    def test_one_point_five(self):
        self.assertEqual(neo_data_token_count_text(1500), "1.5 千トークン")

    def test_truncates_not_rounds(self):
        self.assertEqual(neo_data_token_count_text(1999), "1.9 千トークン")

    # 異常系

    def test_type_error_for_float(self):
        with self.assertRaises(TypeError):
            neo_data_token_count_text(1.5)

    def test_type_error_for_bool(self):
        with self.assertRaises(TypeError):
            neo_data_token_count_text(True)

    def test_value_error_for_negative(self):
        with self.assertRaises(ValueError):
            neo_data_token_count_text(-1)


if __name__ == "__main__":
    unittest.main()
