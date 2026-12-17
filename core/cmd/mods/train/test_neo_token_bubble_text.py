import unittest

from neo_token_bubble_text import token_bubble_text


class TokenBubbleTextTest(unittest.TestCase):
    # 正常系: 3 桁区切りの表示を確認する

    def test_formats_with_thousands_separator(self):
        self.assertEqual(token_bubble_text(1200), "≈ 1,200 トークン")

    def test_formats_large_value(self):
        self.assertEqual(token_bubble_text(1234567), "≈ 1,234,567 トークン")

    # 境界値: 0 と桁の切れ目で区切りが正しく入ることを確認する

    def test_zero_is_valid(self):
        self.assertEqual(token_bubble_text(0), "≈ 0 トークン")

    def test_below_and_at_thousand_boundary(self):
        self.assertEqual(token_bubble_text(999), "≈ 999 トークン")
        self.assertEqual(token_bubble_text(1000), "≈ 1,000 トークン")

    def test_no_separator_for_three_digits_or_less(self):
        self.assertEqual(token_bubble_text(7), "≈ 7 トークン")
        self.assertEqual(token_bubble_text(100), "≈ 100 トークン")

    # 値エラー: 負の値は ValueError になることを確認する

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            token_bubble_text(-1)

    # 型エラー: bool・小数・文字列・None は TypeError になることを確認する

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            token_bubble_text(True)

    def test_float_string_and_none_raise_type_error(self):
        for value in (1.5, "10", None):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    token_bubble_text(value)


if __name__ == "__main__":
    unittest.main()
