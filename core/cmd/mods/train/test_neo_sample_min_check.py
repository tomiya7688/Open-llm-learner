import unittest

from neo_sample_min_check import neo_sample_min_check


class NeoSampleMinCheckTest(unittest.TestCase):
    # 正常系: 最小件数との比較と境界の扱いを確認する

    def test_more_than_minimum_is_ok(self):
        self.assertEqual(neo_sample_min_check(10, 5), {"ok": True, "problems": []})

    def test_equal_to_minimum_is_ok(self):
        self.assertTrue(neo_sample_min_check(5, 5)["ok"])

    def test_zero_count_with_minimum_one_is_not_ok(self):
        result = neo_sample_min_check(0, 1)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["件数が最小に届かない"])

    def test_one_below_minimum_is_not_ok(self):
        self.assertFalse(neo_sample_min_check(4, 5)["ok"])

    def test_zero_count_with_large_minimum_is_not_ok(self):
        self.assertFalse(neo_sample_min_check(0, 100)["ok"])

    def test_minimum_one_and_count_one_is_ok(self):
        self.assertTrue(neo_sample_min_check(1, 1)["ok"])

    def test_very_large_counts(self):
        self.assertTrue(neo_sample_min_check(1000000, 999999)["ok"])

    def test_problems_is_empty_list_when_ok(self):
        self.assertEqual(neo_sample_min_check(3, 2)["problems"], [])

    # 異常系: 型違いと範囲外を確認する

    def test_rejects_bool_count(self):
        with self.assertRaises(TypeError):
            neo_sample_min_check(True, 1)

    def test_rejects_bool_minimum(self):
        with self.assertRaises(TypeError):
            neo_sample_min_check(3, False)

    def test_rejects_float_count(self):
        with self.assertRaises(TypeError):
            neo_sample_min_check(3.0, 1)

    def test_rejects_string_minimum(self):
        with self.assertRaises(TypeError):
            neo_sample_min_check(3, "1")

    def test_rejects_negative_count(self):
        with self.assertRaises(ValueError):
            neo_sample_min_check(-1, 1)

    def test_rejects_zero_minimum(self):
        with self.assertRaises(ValueError):
            neo_sample_min_check(3, 0)

    def test_rejects_negative_minimum(self):
        with self.assertRaises(ValueError):
            neo_sample_min_check(3, -2)

    def test_rejects_none_count(self):
        with self.assertRaises(TypeError):
            neo_sample_min_check(None, 1)


if __name__ == "__main__":
    unittest.main()
