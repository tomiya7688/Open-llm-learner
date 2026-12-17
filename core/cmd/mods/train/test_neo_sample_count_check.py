import unittest

from neo_sample_count_check import sample_count_check


class SampleCountCheckTest(unittest.TestCase):
    # 正常系: 範囲内の値は問題なしとなることを確認する

    def test_typical_count_is_ok(self):
        result = sample_count_check(1000)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 境界値: 下限と上限の両端を確認する

    def test_both_ends_of_range_are_ok(self):
        self.assertTrue(sample_count_check(1)["ok"])
        self.assertTrue(sample_count_check(10_000_000)["ok"])

    def test_just_outside_range_is_problem(self):
        for count in (0, 10_000_001):
            with self.subTest(count=count):
                result = sample_count_check(count)
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)
                self.assertIn("1 以上 10,000,000 以下", result["problems"][0])

    def test_negative_count_is_problem_with_value_shown(self):
        result = sample_count_check(-25)
        self.assertFalse(result["ok"])
        self.assertIn("指定: -25", result["problems"][0])

    # 拒否系: 型違いは TypeError になることを確認する

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            sample_count_check(True)

    def test_rejects_float_str_and_none(self):
        with self.assertRaises(TypeError):
            sample_count_check(10.0)
        with self.assertRaises(TypeError):
            sample_count_check("10")
        with self.assertRaises(TypeError):
            sample_count_check(None)


if __name__ == "__main__":
    unittest.main()
