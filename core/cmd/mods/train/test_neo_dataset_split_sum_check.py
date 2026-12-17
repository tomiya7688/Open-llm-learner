import unittest

from neo_dataset_split_sum_check import neo_dataset_split_sum_check


class NeoDatasetSplitSumCheckTest(unittest.TestCase):
    # 正常系: 合計が 1.0 の時の判定を確認する

    def test_ok_for_simple_split(self):
        self.assertEqual(neo_dataset_split_sum_check([0.8, 0.2]), {"ok": True, "problems": []})

    def test_ok_for_three_parts(self):
        self.assertEqual(neo_dataset_split_sum_check([0.7, 0.2, 0.1])["ok"], True)

    def test_ok_for_integer_split(self):
        self.assertEqual(neo_dataset_split_sum_check([1, 0]), {"ok": True, "problems": []})

    def test_ok_with_zero_part(self):
        self.assertTrue(neo_dataset_split_sum_check([0.0, 1.0])["ok"])

    def test_ok_within_tolerance(self):
        self.assertTrue(neo_dataset_split_sum_check([0.5, 0.5 + 5e-7])["ok"])

    def test_ok_for_many_equal_parts(self):
        self.assertTrue(neo_dataset_split_sum_check([0.1] * 10)["ok"])

    def test_ok_for_long_list(self):
        self.assertTrue(neo_dataset_split_sum_check([0.25, 0.25, 0.25, 0.25])["ok"])

    def test_ok_result_has_empty_problems(self):
        self.assertEqual(neo_dataset_split_sum_check([0.9, 0.1])["problems"], [])

    # 異常系: 合計外れと型違い・範囲外を確認する

    def test_not_ok_when_sum_too_small(self):
        self.assertEqual(
            neo_dataset_split_sum_check([0.5, 0.4]),
            {"ok": False, "problems": ["分割比の合計が 1 ではない"]},
        )

    def test_not_ok_when_sum_too_large(self):
        self.assertFalse(neo_dataset_split_sum_check([0.6, 0.6])["ok"])

    def test_not_ok_just_outside_tolerance(self):
        self.assertFalse(neo_dataset_split_sum_check([0.5, 0.5 + 1e-5])["ok"])

    def test_rejects_non_list(self):
        with self.assertRaises(TypeError):
            neo_dataset_split_sum_check((0.5, 0.5))

    def test_rejects_bool_element(self):
        with self.assertRaises(TypeError):
            neo_dataset_split_sum_check([True, 0.0])

    def test_rejects_string_element(self):
        with self.assertRaises(TypeError):
            neo_dataset_split_sum_check([0.5, "0.5"])

    def test_rejects_single_element(self):
        with self.assertRaises(ValueError):
            neo_dataset_split_sum_check([1.0])

    def test_rejects_negative_element(self):
        with self.assertRaises(ValueError):
            neo_dataset_split_sum_check([1.5, -0.5])

    def test_rejects_nan_element(self):
        with self.assertRaises(ValueError):
            neo_dataset_split_sum_check([float("nan"), 1.0])


if __name__ == "__main__":
    unittest.main()
