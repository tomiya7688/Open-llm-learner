import unittest

from neo_eps_check import neo_eps_check


class EpsCheckTest(unittest.TestCase):
    # 正常系: 範囲内の値は ok になる

    def test_typical_value_is_ok(self):
        self.assertEqual(neo_eps_check(1e-8), {"ok": True, "problems": []})

    def test_upper_boundary_is_ok(self):
        self.assertTrue(neo_eps_check(1e-3)["ok"])

    def test_int_zero_is_out_of_range(self):
        self.assertEqual(neo_eps_check(0), {"ok": False, "problems": ["下駄の値が範囲外"]})

    # 範囲境界: 0 は含まず、1e-3 の直上は範囲外になる

    def test_zero_is_not_ok(self):
        self.assertFalse(neo_eps_check(0.0)["ok"])

    def test_just_above_upper_boundary_is_not_ok(self):
        self.assertEqual(neo_eps_check(1.0001e-3)["problems"], ["下駄の値が範囲外"])

    def test_negative_is_not_ok(self):
        self.assertFalse(neo_eps_check(-1e-8)["ok"])

    def test_nan_is_not_ok(self):
        self.assertFalse(neo_eps_check(float("nan"))["ok"])

    # 型エラー: 数値以外と bool は TypeError になる

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_eps_check("1e-8")

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_eps_check(True)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_eps_check(None)


if __name__ == "__main__":
    unittest.main()
