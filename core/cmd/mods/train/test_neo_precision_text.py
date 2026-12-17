import unittest

from neo_precision_text import neo_precision_text


class PrecisionTextTest(unittest.TestCase):
    # 正常系: 小数第3位の表示と境界値を確認する

    def test_typical_value(self):
        self.assertEqual(neo_precision_text(0.875), "適合率 0.875")

    def test_zero_bound(self):
        self.assertEqual(neo_precision_text(0.0), "適合率 0.000")

    def test_one_bound(self):
        self.assertEqual(neo_precision_text(1.0), "適合率 1.000")

    def test_int_one_is_accepted(self):
        self.assertEqual(neo_precision_text(1), "適合率 1.000")

    def test_int_zero_is_accepted(self):
        self.assertEqual(neo_precision_text(0), "適合率 0.000")

    def test_rounds_to_three_digits(self):
        self.assertEqual(neo_precision_text(0.123456), "適合率 0.123")

    def test_repeating_value_is_rounded(self):
        self.assertEqual(neo_precision_text(0.6666), "適合率 0.667")

    def test_returns_str(self):
        self.assertIsInstance(neo_precision_text(0.5), str)

    # 異常系: 範囲外・非有限・型違いを確認する

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_precision_text(-0.1)

    def test_above_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_precision_text(1.1)

    def test_nan_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_precision_text(float("nan"))

    def test_inf_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_precision_text(float("inf"))

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_precision_text("0.5")

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_precision_text(True)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_precision_text(None)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_precision_text([0.5])


if __name__ == "__main__":
    unittest.main()
