import unittest

from neo_eval_pass_check import eval_pass_check


class TestEvalPassCheckNormal(unittest.TestCase):
    # 正常系: スコアが閾値以上なら ok

    def test_equal_passes(self):
        self.assertEqual(eval_pass_check(0.8, 0.8), {"ok": True, "problems": []})

    def test_above_passes(self):
        self.assertEqual(eval_pass_check(0.9, 0.8), {"ok": True, "problems": []})

    def test_below_fails(self):
        result = eval_pass_check(0.5, 0.8)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_just_below_fails(self):
        self.assertFalse(eval_pass_check(0.79999, 0.8)["ok"])

    def test_zero_zero_passes(self):
        self.assertTrue(eval_pass_check(0, 0)["ok"])

    def test_negative_values_pass(self):
        self.assertTrue(eval_pass_check(-1.0, -2.0)["ok"])

    def test_int_inputs_pass(self):
        self.assertTrue(eval_pass_check(1, 0)["ok"])

    def test_full_score_passes(self):
        self.assertTrue(eval_pass_check(1.0, 1.0)["ok"])

    def test_fail_problem_is_str(self):
        self.assertIsInstance(eval_pass_check(0.1, 0.9)["problems"][0], str)


class TestEvalPassCheckErrors(unittest.TestCase):
    # 異常系: 型違いは TypeError、有限でない値は ValueError

    def test_score_str_type_error(self):
        with self.assertRaises(TypeError):
            eval_pass_check("0.9", 0.8)

    def test_score_none_type_error(self):
        with self.assertRaises(TypeError):
            eval_pass_check(None, 0.8)

    def test_score_bool_type_error(self):
        with self.assertRaises(TypeError):
            eval_pass_check(True, 0.8)

    def test_threshold_str_type_error(self):
        with self.assertRaises(TypeError):
            eval_pass_check(0.5, "0.8")

    def test_threshold_bool_type_error(self):
        with self.assertRaises(TypeError):
            eval_pass_check(0.5, False)

    def test_score_nan_value_error(self):
        with self.assertRaises(ValueError):
            eval_pass_check(float("nan"), 0.8)

    def test_score_inf_value_error(self):
        with self.assertRaises(ValueError):
            eval_pass_check(float("inf"), 0.8)

    def test_threshold_nan_value_error(self):
        with self.assertRaises(ValueError):
            eval_pass_check(0.5, float("nan"))

    def test_threshold_inf_value_error(self):
        with self.assertRaises(ValueError):
            eval_pass_check(0.5, float("-inf"))


if __name__ == "__main__":
    unittest.main()
