import unittest

from neo_sample_pick_check import sample_pick_check


class SamplePickCheckTest(unittest.TestCase):
    # 正常系: 範囲内の件数が ok になることを確認する

    def test_minimum_pick_is_ok(self):
        self.assertEqual(sample_pick_check(1, 1), {"ok": True, "problems": []})

    def test_full_population_is_ok(self):
        self.assertEqual(sample_pick_check(10, 10), {"ok": True, "problems": []})

    def test_middle_value_is_ok(self):
        self.assertEqual(sample_pick_check(5, 10), {"ok": True, "problems": []})

    def test_small_pick_from_large_population_is_ok(self):
        self.assertEqual(sample_pick_check(1, 100), {"ok": True, "problems": []})

    def test_one_below_population_is_ok(self):
        self.assertEqual(sample_pick_check(99, 100), {"ok": True, "problems": []})

    def test_equal_small_values_are_ok(self):
        self.assertEqual(sample_pick_check(3, 3), {"ok": True, "problems": []})

    def test_large_values_are_ok(self):
        self.assertEqual(sample_pick_check(100, 1000), {"ok": True, "problems": []})

    def test_result_has_only_expected_keys(self):
        self.assertEqual(set(sample_pick_check(2, 5).keys()), {"ok", "problems"})

    # 異常系: 範囲外の件数と型違いを確認する

    def test_zero_count_is_out_of_range(self):
        self.assertEqual(sample_pick_check(0, 10), {"ok": False, "problems": ["件数が範囲外"]})

    def test_count_above_population_is_out_of_range(self):
        self.assertEqual(sample_pick_check(11, 10), {"ok": False, "problems": ["件数が範囲外"]})

    def test_negative_count_is_out_of_range(self):
        self.assertEqual(sample_pick_check(-1, 5), {"ok": False, "problems": ["件数が範囲外"]})

    def test_zero_population_is_out_of_range(self):
        self.assertEqual(sample_pick_check(1, 0), {"ok": False, "problems": ["件数が範囲外"]})

    def test_zero_both_is_out_of_range(self):
        self.assertEqual(sample_pick_check(0, 0), {"ok": False, "problems": ["件数が範囲外"]})

    def test_float_count_raises_type_error(self):
        with self.assertRaises(TypeError):
            sample_pick_check(1.0, 5)

    def test_bool_count_raises_type_error(self):
        with self.assertRaises(TypeError):
            sample_pick_check(True, 5)

    def test_string_population_raises_type_error(self):
        with self.assertRaises(TypeError):
            sample_pick_check(1, "5")


if __name__ == "__main__":
    unittest.main()
