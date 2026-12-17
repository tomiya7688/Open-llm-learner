import unittest

from neo_token_count_text import neo_token_count_text


class NeoTokenCountTextTest(unittest.TestCase):
    # 正常系: 3 桁区切りと「トークン」の付与を確認する

    def test_zero_tokens(self):
        self.assertEqual(neo_token_count_text(0), "0 トークン")

    def test_small_count_without_separator(self):
        self.assertEqual(neo_token_count_text(42), "42 トークン")

    def test_three_digit_count(self):
        self.assertEqual(neo_token_count_text(999), "999 トークン")

    def test_example_from_spec(self):
        self.assertEqual(neo_token_count_text(12345), "12,345 トークン")

    def test_thousand_gets_separator(self):
        self.assertEqual(neo_token_count_text(1000), "1,000 トークン")

    def test_million_gets_two_separators(self):
        self.assertEqual(neo_token_count_text(1234567), "1,234,567 トークン")

    def test_exact_ten_thousand(self):
        self.assertEqual(neo_token_count_text(10000), "10,000 トークン")

    def test_large_count(self):
        self.assertEqual(neo_token_count_text(987654321), "987,654,321 トークン")

    # 異常系: 負の値と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_token_count_text(-1)

    def test_rejects_large_negative(self):
        with self.assertRaises(ValueError):
            neo_token_count_text(-12345)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            neo_token_count_text(12.5)

    def test_rejects_bool_true(self):
        with self.assertRaises(TypeError):
            neo_token_count_text(True)

    def test_rejects_bool_false(self):
        with self.assertRaises(TypeError):
            neo_token_count_text(False)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            neo_token_count_text("12345")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_token_count_text(None)

    def test_rejects_integral_float(self):
        with self.assertRaises(TypeError):
            neo_token_count_text(100.0)


if __name__ == "__main__":
    unittest.main()
