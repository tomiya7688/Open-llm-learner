import unittest

from neo_float_range_check import float_range_check


class FloatRangeCheckTest(unittest.TestCase):
    # 正常系: 範囲内の float と int は ok になることを確認する

    def test_float_inside_range_is_ok(self):
        self.assertEqual(float_range_check(0.5, 0.0, 1.0), {"ok": True, "problems": []})

    def test_int_value_is_accepted(self):
        self.assertEqual(float_range_check(2, 0.0, 10.0), {"ok": True, "problems": []})

    # 境界: 下限と上限は含み、わずかな外側は問題にする

    def test_both_bounds_are_included(self):
        self.assertTrue(float_range_check(0.0, 0.0, 1.0)["ok"])
        self.assertTrue(float_range_check(1.0, 0.0, 1.0)["ok"])

    def test_just_outside_bounds_is_problem(self):
        self.assertFalse(float_range_check(-1e-9, 0.0, 1.0)["ok"])
        self.assertFalse(float_range_check(1.0 + 1e-9, 0.0, 1.0)["ok"])

    # 問題の列挙: NaN の値は範囲内と誤判定せず problems に入れる

    def test_nan_value_is_problem(self):
        result = float_range_check(float("nan"), 0.0, 1.0)
        self.assertFalse(result["ok"])
        self.assertIn("NaN", result["problems"][0])

    # 値エラー: NaN の境界と、下限が上限より大きい指定

    def test_nan_bound_raises_value_error(self):
        with self.assertRaises(ValueError):
            float_range_check(0.5, float("nan"), 1.0)

    def test_low_greater_than_high_raises_value_error(self):
        with self.assertRaises(ValueError):
            float_range_check(0.5, 1.0, 0.0)

    # 型エラー: 境界の int・bool と、値の bool・文字列

    def test_rejects_int_bounds(self):
        with self.assertRaises(TypeError):
            float_range_check(0.5, 0, 1.0)

    def test_rejects_bool_and_string_value(self):
        with self.assertRaises(TypeError):
            float_range_check(True, 0.0, 1.0)
        with self.assertRaises(TypeError):
            float_range_check("0.5", 0.0, 1.0)


if __name__ == "__main__":
    unittest.main()
