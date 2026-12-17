import unittest

from neo_epoch_count_check import epoch_count_check


class EpochCountCheckTest(unittest.TestCase):
    # 正常系: 典型の値と両端の境界値が ok になることを確認する

    def test_typical_value_is_ok(self):
        self.assertEqual(epoch_count_check(10), {"ok": True, "problems": []})

    def test_both_bounds_are_ok(self):
        # 1 と 1000 は両端を含むため、どちらも問題にならない
        self.assertTrue(epoch_count_check(1)["ok"])
        self.assertTrue(epoch_count_check(1000)["ok"])

    # 境界値: 範囲のすぐ外側が理由付きで problems に入ることを確認する

    def test_zero_is_rejected(self):
        result = epoch_count_check(0)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("1 以上", result["problems"][0])

    def test_just_above_upper_bound_is_rejected(self):
        result = epoch_count_check(1001)
        self.assertFalse(result["ok"])
        self.assertIn("1000 以下", result["problems"][0])
        self.assertIn("1001", result["problems"][0])

    def test_negative_is_rejected(self):
        result = epoch_count_check(-5)
        self.assertFalse(result["ok"])
        self.assertIn("-5", result["problems"][0])

    def test_result_has_only_ok_and_problems(self):
        self.assertEqual(set(epoch_count_check(3).keys()), {"ok", "problems"})

    # 型エラー: bool、float、文字列は TypeError になることを確認する

    def test_bool_is_type_error(self):
        # True は 1 と同じ値だが、bool は整数として扱わない
        with self.assertRaises(TypeError):
            epoch_count_check(True)

    def test_float_is_type_error(self):
        # 10.0 は値としては整数だが、型が float なので拒否する
        with self.assertRaises(TypeError):
            epoch_count_check(10.0)

    def test_string_and_none_are_type_error(self):
        with self.assertRaises(TypeError):
            epoch_count_check("10")
        with self.assertRaises(TypeError):
            epoch_count_check(None)


if __name__ == "__main__":
    unittest.main()
