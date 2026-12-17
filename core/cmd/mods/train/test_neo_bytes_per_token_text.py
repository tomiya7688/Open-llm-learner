import unittest

from neo_bytes_per_token_text import neo_bytes_per_token_text


class NeoBytesPerTokenTextTest(unittest.TestCase):
    # 正常系: 割り算と小数第1位の四捨五入を確認する

    def test_typical_value(self):
        self.assertEqual(neo_bytes_per_token_text(42, 10), "4.2 バイト/トークン")

    def test_zero_bytes(self):
        self.assertEqual(neo_bytes_per_token_text(0, 5), "0.0 バイト/トークン")

    def test_one_to_one(self):
        self.assertEqual(neo_bytes_per_token_text(1, 1), "1.0 バイト/トークン")

    def test_exact_integer_ratio(self):
        self.assertEqual(neo_bytes_per_token_text(400, 100), "4.0 バイト/トークン")

    def test_rounds_down_below_half(self):
        self.assertEqual(neo_bytes_per_token_text(41, 10), "4.1 バイト/トークン")

    def test_rounds_up_at_half(self):
        self.assertEqual(neo_bytes_per_token_text(45, 10), "4.5 バイト/トークン")

    def test_rounds_half_up_from_thirds(self):
        self.assertEqual(neo_bytes_per_token_text(1, 3), "0.3 バイト/トークン")
        self.assertEqual(neo_bytes_per_token_text(2, 3), "0.7 バイト/トークン")

    def test_large_values(self):
        self.assertEqual(neo_bytes_per_token_text(10_000_000, 2_000_000), "5.0 バイト/トークン")

    # 拒否系: トークン数 0・負の値・型違いを確認する

    def test_rejects_zero_tokens(self):
        with self.assertRaises(ValueError):
            neo_bytes_per_token_text(42, 0)

    def test_rejects_negative_tokens(self):
        with self.assertRaises(ValueError):
            neo_bytes_per_token_text(42, -1)

    def test_rejects_negative_bytes(self):
        with self.assertRaises(ValueError):
            neo_bytes_per_token_text(-1, 10)

    def test_rejects_float_bytes(self):
        with self.assertRaises(TypeError):
            neo_bytes_per_token_text(42.0, 10)

    def test_rejects_float_tokens(self):
        with self.assertRaises(TypeError):
            neo_bytes_per_token_text(42, 10.0)

    def test_rejects_bool_bytes(self):
        with self.assertRaises(TypeError):
            neo_bytes_per_token_text(True, 10)

    def test_rejects_bool_tokens(self):
        with self.assertRaises(TypeError):
            neo_bytes_per_token_text(42, False)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            neo_bytes_per_token_text("42", 10)


if __name__ == "__main__":
    unittest.main()
