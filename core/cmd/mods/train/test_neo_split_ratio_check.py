import unittest

from neo_split_ratio_check import neo_split_ratio_check


class NeoSplitRatioCheckTest(unittest.TestCase):
    # 正常系: 合計が 1.0 の場合を確認する

    def test_typical_split_is_ok(self):
        self.assertEqual(neo_split_ratio_check(0.8, 0.1, 0.1), {"ok": True, "problems": []})

    def test_float_rounding_is_ok(self):
        self.assertTrue(neo_split_ratio_check(0.7, 0.2, 0.1)["ok"])

    def test_all_in_train_is_ok(self):
        self.assertTrue(neo_split_ratio_check(1.0, 0.0, 0.0)["ok"])

    def test_equal_thirds_is_ok(self):
        self.assertTrue(neo_split_ratio_check(1 / 3, 1 / 3, 1 / 3)["ok"])

    def test_tiny_error_within_tolerance_is_ok(self):
        self.assertTrue(neo_split_ratio_check(0.5, 0.3, 0.2 + 5e-7)["ok"])

    def test_integer_ratios_are_accepted(self):
        self.assertTrue(neo_split_ratio_check(1, 0, 0)["ok"])

    def test_zero_valid_and_test_is_ok(self):
        self.assertTrue(neo_split_ratio_check(0.9, 0.0, 0.1)["ok"])

    def test_result_has_empty_problems_when_ok(self):
        self.assertEqual(neo_split_ratio_check(0.6, 0.2, 0.2)["problems"], [])

    # 異常系: 合計のずれ、型違い、範囲外を確認する

    def test_sum_below_one_is_not_ok(self):
        result = neo_split_ratio_check(0.5, 0.2, 0.2)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_sum_above_one_is_not_ok(self):
        self.assertFalse(neo_split_ratio_check(0.8, 0.2, 0.2)["ok"])

    def test_error_just_over_tolerance_is_not_ok(self):
        self.assertFalse(neo_split_ratio_check(0.5, 0.3, 0.2 + 1e-5)["ok"])

    def test_rejects_bool_ratio(self):
        with self.assertRaises(TypeError):
            neo_split_ratio_check(True, 0.0, 0.0)

    def test_rejects_string_ratio(self):
        with self.assertRaises(TypeError):
            neo_split_ratio_check(0.8, "0.1", 0.1)

    def test_rejects_none_ratio(self):
        with self.assertRaises(TypeError):
            neo_split_ratio_check(0.8, 0.1, None)

    def test_rejects_negative_ratio(self):
        with self.assertRaises(ValueError):
            neo_split_ratio_check(1.5, -0.5, 0.0)

    def test_rejects_nan_ratio(self):
        with self.assertRaises(ValueError):
            neo_split_ratio_check(float("nan"), 0.0, 1.0)


if __name__ == "__main__":
    unittest.main()
