import unittest

from neo_linear_decay_value import neo_linear_decay_value


class NeoLinearDecayValueNormalTest(unittest.TestCase):
    # 正常系: 線形減衰の値と頭打ちを確認する

    def test_step_zero_returns_base(self):
        self.assertEqual(neo_linear_decay_value(0.1, 0, 100), 0.1)

    def test_half_way(self):
        self.assertEqual(neo_linear_decay_value(1.0, 50, 100), 0.5)

    def test_quarter_way(self):
        self.assertEqual(neo_linear_decay_value(2.0, 25, 100), 1.5)

    def test_step_equal_total_is_zero(self):
        self.assertEqual(neo_linear_decay_value(0.5, 100, 100), 0.0)

    def test_step_over_total_is_zero(self):
        self.assertEqual(neo_linear_decay_value(0.5, 250, 100), 0.0)

    def test_six_decimal_rounding(self):
        self.assertEqual(neo_linear_decay_value(1.0, 1, 3), 0.666667)

    def test_int_base_accepted(self):
        self.assertEqual(neo_linear_decay_value(1, 1, 4), 0.75)

    def test_returns_float(self):
        self.assertIsInstance(neo_linear_decay_value(1.0, 1, 4), float)

    def test_monotonic_decrease(self):
        first = neo_linear_decay_value(1.0, 10, 100)
        second = neo_linear_decay_value(1.0, 20, 100)
        self.assertGreater(first, second)

    def test_total_one_step_one_is_zero(self):
        self.assertEqual(neo_linear_decay_value(3.0, 1, 1), 0.0)


class NeoLinearDecayValueErrorTest(unittest.TestCase):
    # 異常系: 型違いと範囲外を確認する

    def test_base_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_linear_decay_value("1.0", 1, 10)

    def test_base_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_linear_decay_value(True, 1, 10)

    def test_step_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_linear_decay_value(1.0, 1.0, 10)

    def test_total_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_linear_decay_value(1.0, 1, 10.0)

    def test_step_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_linear_decay_value(1.0, False, 10)

    def test_base_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_linear_decay_value(0.0, 1, 10)

    def test_base_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_linear_decay_value(-1.0, 1, 10)

    def test_base_inf_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_linear_decay_value(float("inf"), 1, 10)

    def test_negative_step_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_linear_decay_value(1.0, -1, 10)

    def test_total_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_linear_decay_value(1.0, 0, 0)


if __name__ == "__main__":
    unittest.main()
