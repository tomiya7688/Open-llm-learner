import unittest

from neo_early_stop_check import neo_early_stop_check


class NeoEarlyStopCheckTest(unittest.TestCase):
    # 正常系: 改善の有無の判定を確認する

    def test_no_improvement_returns_true(self):
        self.assertTrue(neo_early_stop_check([0.5, 1.0, 0.6, 0.7], 3))

    def test_improvement_returns_false(self):
        self.assertFalse(neo_early_stop_check([1.0, 0.8, 0.9, 0.5], 2))

    def test_equal_minimum_counts_as_no_improvement(self):
        self.assertTrue(neo_early_stop_check([0.5, 0.9, 0.5], 1))

    def test_too_few_losses_returns_false(self):
        self.assertFalse(neo_early_stop_check([1.0, 2.0], 2))

    def test_empty_losses_returns_false(self):
        self.assertFalse(neo_early_stop_check([], 1))

    def test_int_losses_are_accepted(self):
        self.assertTrue(neo_early_stop_check([3, 1, 2, 4], 2))

    def test_single_earlier_point_is_compared(self):
        self.assertFalse(neo_early_stop_check([2.0, 1.0, 0.5], 1))

    def test_patience_equal_to_length_returns_false(self):
        self.assertFalse(neo_early_stop_check([1.0, 2.0, 3.0], 3))

    # 異常系: 型違いと範囲外を確認する

    def test_rejects_non_list_losses(self):
        with self.assertRaises(TypeError):
            neo_early_stop_check((1.0, 2.0), 1)

    def test_rejects_non_numeric_element(self):
        with self.assertRaises(TypeError):
            neo_early_stop_check([1.0, "x"], 1)

    def test_rejects_bool_element(self):
        with self.assertRaises(TypeError):
            neo_early_stop_check([1.0, True], 1)

    def test_rejects_bool_or_float_patience(self):
        with self.assertRaises(TypeError):
            neo_early_stop_check([1.0], True)
        with self.assertRaises(TypeError):
            neo_early_stop_check([1.0], 1.0)

    def test_rejects_none_losses(self):
        with self.assertRaises(TypeError):
            neo_early_stop_check(None, 1)

    def test_rejects_string_patience(self):
        with self.assertRaises(TypeError):
            neo_early_stop_check([1.0, 2.0], "1")

    def test_rejects_patience_below_one(self):
        with self.assertRaises(ValueError):
            neo_early_stop_check([1.0, 2.0], 0)

    def test_rejects_nonfinite_loss(self):
        with self.assertRaises(ValueError):
            neo_early_stop_check([float("nan"), 1.0], 1)
        with self.assertRaises(ValueError):
            neo_early_stop_check([float("inf")], 1)


if __name__ == "__main__":
    unittest.main()
