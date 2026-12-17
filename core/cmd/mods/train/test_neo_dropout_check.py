import unittest

from neo_dropout_check import dropout_check


class DropoutCheckTest(unittest.TestCase):
    # 正常系: 典型的な値と境界の値が ok になることを確認する

    def test_typical_value_is_ok(self):
        self.assertEqual(dropout_check(0.1), {"ok": True, "problems": []})

    def test_both_bounds_are_ok(self):
        # 0 と 0.5 は両端を含むため、どちらも問題にならない
        self.assertTrue(dropout_check(0.0)["ok"])
        self.assertTrue(dropout_check(0.5)["ok"])

    def test_int_zero_is_ok(self):
        self.assertTrue(dropout_check(0)["ok"])

    # 境界値: 0.5 を超える値は理由付きで problems に入ることを確認する

    def test_just_above_half_is_rejected_with_reason(self):
        result = dropout_check(0.5000001)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("0.5 以下", result["problems"][0])
        self.assertIn("不安定", result["problems"][0])

    def test_int_one_is_rejected(self):
        # 1 は 0.5 を超えるため、int でも範囲外として problems に入る
        result = dropout_check(1)
        self.assertFalse(result["ok"])
        self.assertIn("0.5 以下", result["problems"][0])

    def test_negative_is_rejected(self):
        result = dropout_check(-0.2)
        self.assertFalse(result["ok"])
        self.assertIn("0 以上", result["problems"][0])

    # 値エラー: NaN は problems に入ることを確認する

    def test_nan_is_rejected(self):
        result = dropout_check(float("nan"))
        self.assertFalse(result["ok"])
        self.assertIn("有限", result["problems"][0])

    # 型エラー: bool と数値以外は TypeError になることを確認する

    def test_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            dropout_check(True)

    def test_non_numeric_is_type_error(self):
        with self.assertRaises(TypeError):
            dropout_check("0.1")
        with self.assertRaises(TypeError):
            dropout_check(None)


if __name__ == "__main__":
    unittest.main()
