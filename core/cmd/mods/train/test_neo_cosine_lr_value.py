import unittest

from neo_cosine_lr_value import neo_cosine_lr_value


class NeoCosineLrValueTest(unittest.TestCase):
    # 正常系: コサイン減衰の値を確認する

    def test_start_returns_base(self):
        self.assertEqual(neo_cosine_lr_value(0.1, 0, 100), 0.1)

    def test_end_returns_zero(self):
        self.assertEqual(neo_cosine_lr_value(0.1, 100, 100), 0.0)

    def test_midpoint_returns_half_base(self):
        self.assertEqual(neo_cosine_lr_value(0.2, 50, 100), 0.1)

    def test_quarter_point(self):
        # cos(π/4) = √2/2 なので 0.5 × 1 × (1 + √2/2) = 0.853553
        self.assertEqual(neo_cosine_lr_value(1.0, 25, 100), 0.853553)

    def test_step_beyond_total_is_clamped(self):
        self.assertEqual(neo_cosine_lr_value(0.1, 500, 100), 0.0)

    def test_int_base_accepted(self):
        self.assertEqual(neo_cosine_lr_value(1, 0, 10), 1.0)

    def test_rounds_to_six_digits(self):
        value = neo_cosine_lr_value(0.001, 1, 3)
        self.assertEqual(value, round(value, 6))

    def test_decreases_monotonically(self):
        values = [neo_cosine_lr_value(1.0, s, 10) for s in range(11)]
        self.assertEqual(values, sorted(values, reverse=True))

    # 異常系: 範囲外と型違いを確認する

    def test_rejects_zero_base(self):
        with self.assertRaises(ValueError):
            neo_cosine_lr_value(0.0, 0, 10)

    def test_rejects_negative_base(self):
        with self.assertRaises(ValueError):
            neo_cosine_lr_value(-0.1, 0, 10)

    def test_rejects_nan_base(self):
        with self.assertRaises(ValueError):
            neo_cosine_lr_value(float("nan"), 0, 10)

    def test_rejects_negative_step(self):
        with self.assertRaises(ValueError):
            neo_cosine_lr_value(0.1, -1, 10)

    def test_rejects_zero_total(self):
        with self.assertRaises(ValueError):
            neo_cosine_lr_value(0.1, 0, 0)

    def test_rejects_bool_base(self):
        with self.assertRaises(TypeError):
            neo_cosine_lr_value(True, 0, 10)

    def test_rejects_float_step(self):
        with self.assertRaises(TypeError):
            neo_cosine_lr_value(0.1, 1.0, 10)

    def test_rejects_bool_total(self):
        with self.assertRaises(TypeError):
            neo_cosine_lr_value(0.1, 0, True)

    def test_rejects_str_base(self):
        with self.assertRaises(TypeError):
            neo_cosine_lr_value("0.1", 0, 10)


if __name__ == "__main__":
    unittest.main()
