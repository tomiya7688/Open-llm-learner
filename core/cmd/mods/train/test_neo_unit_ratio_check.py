import unittest

from neo_unit_ratio_check import unit_ratio_check


class UnitRatioCheckTest(unittest.TestCase):
    # 正常系: 範囲内の値は ok になることを確認する

    def test_middle_value_is_ok(self):
        self.assertEqual(unit_ratio_check(0.5), {"ok": True, "problems": []})

    def test_int_zero_and_one_are_ok(self):
        self.assertEqual(unit_ratio_check(0), {"ok": True, "problems": []})
        self.assertEqual(unit_ratio_check(1), {"ok": True, "problems": []})

    # 境界: 0.0 と 1.0 は含み、その外側は問題にする

    def test_both_ends_are_included(self):
        self.assertTrue(unit_ratio_check(0.0)["ok"])
        self.assertTrue(unit_ratio_check(1.0)["ok"])

    def test_just_outside_bounds_is_problem(self):
        self.assertFalse(unit_ratio_check(-0.000001)["ok"])
        self.assertFalse(unit_ratio_check(1.000001)["ok"])

    # 問題の列挙: 範囲外と非有限値を problems に入れる

    def test_out_of_range_reports_problem(self):
        result = unit_ratio_check(1.5)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_nan_and_infinity_are_problems(self):
        self.assertIn("NaN", unit_ratio_check(float("nan"))["problems"][0])
        self.assertIn("無限大", unit_ratio_check(float("inf"))["problems"][0])
        self.assertFalse(unit_ratio_check(float("-inf"))["ok"])

    # 型エラー: bool と文字列は数値として扱わない

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            unit_ratio_check(True)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            unit_ratio_check("0.5")


if __name__ == "__main__":
    unittest.main()
