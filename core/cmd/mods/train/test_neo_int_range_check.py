import unittest

from neo_int_range_check import int_range_check


class IntRangeCheckTest(unittest.TestCase):
    # 正常系: 範囲内の値は ok になることを確認する

    def test_value_inside_range_is_ok(self):
        self.assertEqual(int_range_check(5, 0, 10), {"ok": True, "problems": []})

    def test_low_equals_high_is_allowed(self):
        self.assertEqual(int_range_check(3, 3, 3), {"ok": True, "problems": []})

    # 境界: 下限と上限は含む

    def test_both_bounds_are_included(self):
        self.assertTrue(int_range_check(0, 0, 10)["ok"])
        self.assertTrue(int_range_check(10, 0, 10)["ok"])

    def test_below_low_reports_problem(self):
        result = int_range_check(-1, 0, 10)
        self.assertFalse(result["ok"])
        self.assertIn("下限", result["problems"][0])

    def test_above_high_reports_problem(self):
        result = int_range_check(11, 0, 10)
        self.assertFalse(result["ok"])
        self.assertIn("上限", result["problems"][0])

    # 値エラー: 下限が上限より大きい指定は例外にする

    def test_low_greater_than_high_raises_value_error(self):
        with self.assertRaises(ValueError):
            int_range_check(5, 10, 0)

    # 型エラー: bool と float は int として扱わない

    def test_rejects_bool_value_and_bounds(self):
        with self.assertRaises(TypeError):
            int_range_check(True, 0, 10)
        with self.assertRaises(TypeError):
            int_range_check(1, False, 10)

    def test_rejects_float_value(self):
        with self.assertRaises(TypeError):
            int_range_check(1.0, 0, 10)


if __name__ == "__main__":
    unittest.main()
