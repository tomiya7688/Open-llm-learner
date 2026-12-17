import unittest

from neo_label_smoothing_check import label_smoothing_check


class LabelSmoothingCheckTest(unittest.TestCase):
    # 正常系: 典型的な値と境界の値が ok になることを確認する

    def test_typical_value_is_ok(self):
        self.assertEqual(label_smoothing_check(0.1), {"ok": True, "problems": []})

    def test_both_bounds_are_ok(self):
        # 0 と 0.3 は両端を含むため、どちらも問題にならない
        self.assertTrue(label_smoothing_check(0.0)["ok"])
        self.assertTrue(label_smoothing_check(0.3)["ok"])

    def test_int_zero_is_ok(self):
        self.assertTrue(label_smoothing_check(0)["ok"])

    # 境界値: 範囲のすぐ外側が理由付きで problems に入ることを確認する

    def test_just_above_upper_bound_is_rejected(self):
        result = label_smoothing_check(0.31)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("0.3 以下", result["problems"][0])
        self.assertIn("確信度", result["problems"][0])

    def test_negative_is_rejected(self):
        result = label_smoothing_check(-0.01)
        self.assertFalse(result["ok"])
        self.assertIn("0 以上", result["problems"][0])

    def test_message_shows_the_given_value(self):
        result = label_smoothing_check(0.5)
        self.assertIn("0.5", result["problems"][0])

    # 値エラー: NaN と無限大は problems に入ることを確認する

    def test_nan_and_inf_are_rejected(self):
        for value in (float("nan"), float("inf")):
            with self.subTest(value=value):
                result = label_smoothing_check(value)
                self.assertFalse(result["ok"])
                self.assertIn("有限", result["problems"][0])

    # 型エラー: bool と数値以外は TypeError になることを確認する

    def test_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            label_smoothing_check(False)

    def test_non_numeric_is_type_error(self):
        with self.assertRaises(TypeError):
            label_smoothing_check("0.1")
        with self.assertRaises(TypeError):
            label_smoothing_check(None)


if __name__ == "__main__":
    unittest.main()
