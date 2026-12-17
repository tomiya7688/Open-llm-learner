import unittest

from neo_threshold_check import neo_threshold_check


class ThresholdCheckTest(unittest.TestCase):
    # 正常系: 範囲内の閾値と結果の形を確認する

    def test_zero_is_ok(self):
        self.assertTrue(neo_threshold_check(0.0)["ok"])

    def test_one_is_ok(self):
        self.assertTrue(neo_threshold_check(1.0)["ok"])

    def test_middle_is_ok(self):
        self.assertTrue(neo_threshold_check(0.5)["ok"])

    def test_int_zero_is_ok(self):
        self.assertTrue(neo_threshold_check(0)["ok"])

    def test_int_one_is_ok(self):
        self.assertTrue(neo_threshold_check(1)["ok"])

    def test_ok_problems_is_empty(self):
        self.assertEqual(neo_threshold_check(0.25)["problems"], [])

    def test_ok_exact_dict(self):
        self.assertEqual(neo_threshold_check(0.99), {"ok": True, "problems": []})

    def test_near_upper_bound_is_ok(self):
        self.assertTrue(neo_threshold_check(0.999999)["ok"])

    # 異常系: 範囲外・非有限・型違いを確認する

    def test_negative_is_not_ok(self):
        self.assertFalse(neo_threshold_check(-0.01)["ok"])

    def test_above_one_is_not_ok(self):
        self.assertFalse(neo_threshold_check(1.01)["ok"])

    def test_nan_is_not_ok(self):
        self.assertFalse(neo_threshold_check(float("nan"))["ok"])

    def test_inf_is_not_ok(self):
        self.assertFalse(neo_threshold_check(float("inf"))["ok"])

    def test_failure_message(self):
        self.assertEqual(neo_threshold_check(2.0)["problems"], ["閾値が範囲外"])

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_threshold_check("0.5")

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_threshold_check(True)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_threshold_check(None)


if __name__ == "__main__":
    unittest.main()
