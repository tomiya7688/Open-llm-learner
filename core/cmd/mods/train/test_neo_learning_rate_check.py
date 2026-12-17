import unittest

from neo_learning_rate_check import learning_rate_check


class LearningRateCheckTest(unittest.TestCase):
    # 正常系: 典型の値と text の形式を確認する

    def test_typical_value_is_ok_with_text(self):
        self.assertEqual(
            learning_rate_check(1e-4),
            {"ok": True, "problems": [], "text": "1.00e-04"},
        )

    def test_text_uses_two_digit_mantissa(self):
        # '.2e' 形式は仮数部を小数点以下 2 桁で揃える
        self.assertEqual(learning_rate_check(0.25)["text"], "2.50e-01")

    def test_both_bounds_are_ok(self):
        # 1e-7 と 1.0 は両端を含むため、どちらも問題にならない
        self.assertTrue(learning_rate_check(1e-7)["ok"])
        self.assertTrue(learning_rate_check(1.0)["ok"])

    def test_int_one_is_ok(self):
        # int の 1 は上限ちょうどなので範囲内。text は '.2e' で整形される
        result = learning_rate_check(1)
        self.assertTrue(result["ok"])
        self.assertEqual(result["text"], "1.00e+00")

    # 境界値: 範囲外は problems に入り、text は有限な値なら付くことを確認する

    def test_below_lower_bound_is_rejected_with_text(self):
        result = learning_rate_check(1e-8)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("1e-7 以上", result["problems"][0])
        self.assertEqual(result["text"], "1.00e-08")

    def test_above_upper_bound_is_rejected(self):
        result = learning_rate_check(1.5)
        self.assertFalse(result["ok"])
        self.assertIn("1.0 以下", result["problems"][0])

    # 値エラー: NaN は problems に入り、text は空になることを確認する

    def test_nan_is_rejected_with_empty_text(self):
        result = learning_rate_check(float("nan"))
        self.assertFalse(result["ok"])
        self.assertIn("有限", result["problems"][0])
        self.assertEqual(result["text"], "")

    # 型エラー: bool と数値以外は TypeError になることを確認する

    def test_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            learning_rate_check(True)

    def test_non_numeric_is_type_error(self):
        with self.assertRaises(TypeError):
            learning_rate_check("1e-4")
        with self.assertRaises(TypeError):
            learning_rate_check(None)


if __name__ == "__main__":
    unittest.main()
