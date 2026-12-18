import unittest

from neo_momentum_check import neo_momentum_check


class MomentumCheckTest(unittest.TestCase):
    # 正常系: 範囲内の値は ok になる

    def test_typical_value_is_ok(self):
        self.assertEqual(neo_momentum_check(0.9), {"ok": True, "problems": []})

    def test_zero_is_ok(self):
        self.assertTrue(neo_momentum_check(0.0)["ok"])

    def test_int_zero_is_ok(self):
        self.assertTrue(neo_momentum_check(0)["ok"])

    # 範囲境界: 0.0 と 0.99 は含み、その外側は範囲外になる

    def test_upper_boundary_is_ok(self):
        self.assertTrue(neo_momentum_check(0.99)["ok"])

    def test_above_upper_boundary_is_not_ok(self):
        self.assertEqual(neo_momentum_check(0.991)["problems"], ["運動量が範囲外"])

    def test_negative_is_not_ok(self):
        self.assertFalse(neo_momentum_check(-0.1)["ok"])

    def test_nan_is_not_ok(self):
        self.assertFalse(neo_momentum_check(float("nan"))["ok"])

    # 型エラー: 数値以外と bool は TypeError になる

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_momentum_check("0.9")

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_momentum_check(False)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_momentum_check([0.9])


if __name__ == "__main__":
    unittest.main()
