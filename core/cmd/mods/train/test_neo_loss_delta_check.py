import unittest

from neo_loss_delta_check import check_loss_delta


class CheckLossDeltaTest(unittest.TestCase):
    # 正常系: 差が 0.5 以下の時は ok になることを確認する

    def test_same_loss_is_ok(self):
        self.assertEqual(check_loss_delta(1.0, 1.0), {"ok": True, "problems": []})

    def test_small_increase_is_ok(self):
        self.assertTrue(check_loss_delta(1.0, 1.3)["ok"])

    def test_small_decrease_is_ok(self):
        self.assertTrue(check_loss_delta(1.3, 1.0)["ok"])

    def test_boundary_increase_is_ok(self):
        self.assertTrue(check_loss_delta(1.0, 1.5)["ok"])

    def test_boundary_decrease_is_ok(self):
        self.assertTrue(check_loss_delta(1.5, 1.0)["ok"])

    def test_int_inputs_are_ok(self):
        self.assertTrue(check_loss_delta(2, 2)["ok"])

    def test_zero_loss_small_change_is_ok(self):
        self.assertTrue(check_loss_delta(0.0, 0.4)["ok"])

    def test_negative_loss_small_change_is_ok(self):
        self.assertTrue(check_loss_delta(-1.0, -0.6)["ok"])

    def test_ok_result_has_empty_problems(self):
        self.assertEqual(check_loss_delta(0.5, 0.6)["problems"], [])

    # 異常系: 急変と型違いを確認する

    def test_large_increase_reports_problem(self):
        self.assertEqual(
            check_loss_delta(1.0, 1.6), {"ok": False, "problems": ["損失の急変"]}
        )

    def test_large_decrease_reports_problem(self):
        self.assertEqual(
            check_loss_delta(2.0, 1.0), {"ok": False, "problems": ["損失の急変"]}
        )

    def test_just_over_boundary_reports_problem(self):
        self.assertFalse(check_loss_delta(1.0, 1.5000001)["ok"])

    def test_nan_reports_problem(self):
        self.assertFalse(check_loss_delta(1.0, float("nan"))["ok"])

    def test_inf_reports_problem(self):
        self.assertFalse(check_loss_delta(1.0, float("inf"))["ok"])

    def test_bool_before_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_loss_delta(True, 1.0)

    def test_bool_after_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_loss_delta(1.0, False)

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_loss_delta("1.0", 1.0)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_loss_delta(1.0, None)


if __name__ == "__main__":
    unittest.main()
