import unittest

from neo_grad_norm_check import neo_grad_norm_check


class NeoGradNormCheckTest(unittest.TestCase):
    # 正常系: 上限以下は ok、超えたら問題を返すことを確認する

    def test_below_limit_is_ok(self):
        self.assertEqual(neo_grad_norm_check(0.5, 1.0), {"ok": True, "problems": []})

    def test_equal_to_limit_is_ok(self):
        self.assertEqual(neo_grad_norm_check(1.0, 1.0), {"ok": True, "problems": []})

    def test_zero_norm_is_ok(self):
        self.assertTrue(neo_grad_norm_check(0.0, 5.0)["ok"])

    def test_above_limit_reports_problem(self):
        result = neo_grad_norm_check(2.0, 1.0)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["勾配が大きすぎる"])

    def test_integer_inputs_are_accepted(self):
        self.assertTrue(neo_grad_norm_check(3, 10)["ok"])

    def test_large_limit_accepts_large_norm(self):
        self.assertTrue(neo_grad_norm_check(999.0, 1000.0)["ok"])

    def test_tiny_excess_is_reported(self):
        self.assertFalse(neo_grad_norm_check(1.0001, 1.0)["ok"])

    def test_problems_is_list_of_text_when_ok(self):
        self.assertIsInstance(neo_grad_norm_check(0.1, 1.0)["problems"], list)

    # 異常系: 型違いと範囲外を確認する

    def test_rejects_bool_norm(self):
        with self.assertRaises(TypeError):
            neo_grad_norm_check(True, 1.0)

    def test_rejects_bool_limit(self):
        with self.assertRaises(TypeError):
            neo_grad_norm_check(0.5, False)

    def test_rejects_string_norm(self):
        with self.assertRaises(TypeError):
            neo_grad_norm_check("0.5", 1.0)

    def test_rejects_none_limit(self):
        with self.assertRaises(TypeError):
            neo_grad_norm_check(0.5, None)

    def test_rejects_negative_norm(self):
        with self.assertRaises(ValueError):
            neo_grad_norm_check(-0.1, 1.0)

    def test_rejects_nan_norm(self):
        with self.assertRaises(ValueError):
            neo_grad_norm_check(float("nan"), 1.0)

    def test_rejects_zero_limit(self):
        with self.assertRaises(ValueError):
            neo_grad_norm_check(0.5, 0.0)

    def test_rejects_infinite_limit(self):
        with self.assertRaises(ValueError):
            neo_grad_norm_check(0.5, float("inf"))


if __name__ == "__main__":
    unittest.main()
