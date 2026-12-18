import unittest

from neo_warmup_percent_text import neo_warmup_percent_text


class NeoWarmupPercentTextNormalTest(unittest.TestCase):
    # 正常系: 切り捨ての百分率と 100% への頭打ちを確認する

    def test_start_is_zero_percent(self):
        self.assertEqual(neo_warmup_percent_text(0, 100), "ウォームアップ 0%")

    def test_half_way(self):
        self.assertEqual(neo_warmup_percent_text(50, 100), "ウォームアップ 50%")

    def test_truncates_fraction(self):
        self.assertEqual(neo_warmup_percent_text(1, 3), "ウォームアップ 33%")

    def test_truncates_not_rounds(self):
        self.assertEqual(neo_warmup_percent_text(2, 3), "ウォームアップ 66%")

    def test_step_equal_warmup_is_100(self):
        self.assertEqual(neo_warmup_percent_text(100, 100), "ウォームアップ 100%")

    def test_step_over_warmup_is_100(self):
        self.assertEqual(neo_warmup_percent_text(500, 100), "ウォームアップ 100%")

    def test_warmup_one_step_zero(self):
        self.assertEqual(neo_warmup_percent_text(0, 1), "ウォームアップ 0%")

    def test_warmup_one_step_one(self):
        self.assertEqual(neo_warmup_percent_text(1, 1), "ウォームアップ 100%")

    def test_prefix_text(self):
        self.assertTrue(neo_warmup_percent_text(9, 10).startswith("ウォームアップ "))

    def test_returns_str(self):
        self.assertIsInstance(neo_warmup_percent_text(9, 10), str)


class NeoWarmupPercentTextErrorTest(unittest.TestCase):
    # 異常系: 型違いと範囲外を確認する

    def test_step_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_warmup_percent_text(1.0, 10)

    def test_warmup_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_warmup_percent_text(1, 10.0)

    def test_step_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_warmup_percent_text(True, 10)

    def test_warmup_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_warmup_percent_text(1, True)

    def test_step_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_warmup_percent_text("1", 10)

    def test_negative_step_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_warmup_percent_text(-1, 10)

    def test_warmup_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_warmup_percent_text(1, 0)

    def test_warmup_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_warmup_percent_text(1, -10)

    def test_none_warmup_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_warmup_percent_text(1, None)


if __name__ == "__main__":
    unittest.main()
