import unittest

from neo_weight_decay_check import weight_decay_check


class WeightDecayCheckTest(unittest.TestCase):
    # 正常系: 典型的な値と境界の値が ok になることを確認する

    def test_typical_value_is_ok(self):
        self.assertEqual(weight_decay_check(0.01), {"ok": True, "problems": []})

    def test_both_bounds_are_ok(self):
        # 0 と 1 は両端を含むため、どちらも問題にならない
        self.assertTrue(weight_decay_check(0.0)["ok"])
        self.assertTrue(weight_decay_check(1.0)["ok"])

    def test_int_zero_and_one_are_ok(self):
        # int の 0 と 1 も数値として範囲内に入る
        self.assertTrue(weight_decay_check(0)["ok"])
        self.assertTrue(weight_decay_check(1)["ok"])

    # 境界値: 範囲のすぐ外側が problems になることを確認する

    def test_just_below_zero_is_rejected(self):
        result = weight_decay_check(-0.001)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("0 以上", result["problems"][0])

    def test_just_above_one_is_rejected(self):
        result = weight_decay_check(1.0001)
        self.assertFalse(result["ok"])
        self.assertIn("1 以下", result["problems"][0])
        self.assertIn("1.0001", result["problems"][0])

    def test_message_shows_the_given_value(self):
        result = weight_decay_check(-0.5)
        self.assertIn("-0.5", result["problems"][0])

    # 値エラー: NaN と無限大は problems に入ることを確認する

    def test_nan_and_inf_are_rejected(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                result = weight_decay_check(value)
                self.assertFalse(result["ok"])
                self.assertIn("有限", result["problems"][0])

    # 型エラー: bool と数値以外は TypeError になることを確認する

    def test_bool_is_type_error(self):
        # True は 1 と同じ値だが、bool は数値として扱わない
        with self.assertRaises(TypeError):
            weight_decay_check(True)
        with self.assertRaises(TypeError):
            weight_decay_check(False)

    def test_non_numeric_is_type_error(self):
        with self.assertRaises(TypeError):
            weight_decay_check("0.1")
        with self.assertRaises(TypeError):
            weight_decay_check(None)


if __name__ == "__main__":
    unittest.main()
