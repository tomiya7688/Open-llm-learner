import unittest

from neo_lr_warn_check import neo_lr_warn_check


class LrWarnCheckTest(unittest.TestCase):
    # 正常系: 範囲内の学習率は ok になる

    def test_typical_value_is_ok(self):
        self.assertEqual(neo_lr_warn_check(3e-4), {"ok": True, "problems": []})

    def test_int_one_is_warned_as_large(self):
        self.assertEqual(neo_lr_warn_check(1), {"ok": False, "problems": ["学習率が大きい"]})

    # 範囲境界: 1e-2 は ok、その直上は警告になる

    def test_upper_boundary_is_ok(self):
        self.assertTrue(neo_lr_warn_check(1e-2)["ok"])

    def test_just_above_upper_boundary_is_warned(self):
        self.assertEqual(neo_lr_warn_check(1.0001e-2)["problems"], ["学習率が大きい"])

    def test_smallest_positive_is_ok(self):
        self.assertTrue(neo_lr_warn_check(1e-12)["ok"])

    # 異常系: 0 以下・非有限は ValueError、型違いは TypeError

    def test_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_lr_warn_check(0.0)

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_lr_warn_check(-1e-3)

    def test_nan_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_lr_warn_check(float("nan"))

    def test_infinity_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_lr_warn_check(float("inf"))

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_lr_warn_check("1e-3")

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_lr_warn_check(True)


if __name__ == "__main__":
    unittest.main()
