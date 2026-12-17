import unittest

from neo_power_text import power_text


class PowerTextTest(unittest.TestCase):
    # 正常系: 小数第1位の表示と四捨五入を確認する

    def test_formats_one_decimal(self):
        self.assertEqual(power_text(85.0), "85.0 W")

    def test_zero_is_shown(self):
        self.assertEqual(power_text(0), "0.0 W")

    def test_int_is_shown_with_decimal(self):
        self.assertEqual(power_text(12), "12.0 W")

    def test_rounds_down_below_half(self):
        self.assertEqual(power_text(99.94), "99.9 W")

    def test_rounds_half_up(self):
        self.assertEqual(power_text(0.25), "0.3 W")

    def test_rounds_up_to_next_integer(self):
        self.assertEqual(power_text(99.95), "100.0 W")

    def test_large_value_is_shown(self):
        self.assertEqual(power_text(1000.0), "1000.0 W")

    def test_tiny_value_rounds_to_zero(self):
        self.assertEqual(power_text(0.04), "0.0 W")

    # 異常系: 負・非有限・型違いを確認する

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            power_text(-1.0)

    def test_small_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            power_text(-0.1)

    def test_inf_raises_value_error(self):
        with self.assertRaises(ValueError):
            power_text(float("inf"))

    def test_nan_raises_value_error(self):
        with self.assertRaises(ValueError):
            power_text(float("nan"))

    def test_true_raises_type_error(self):
        with self.assertRaises(TypeError):
            power_text(True)

    def test_false_raises_type_error(self):
        with self.assertRaises(TypeError):
            power_text(False)

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            power_text("85")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            power_text(None)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            power_text([85.0])


if __name__ == "__main__":
    unittest.main()
