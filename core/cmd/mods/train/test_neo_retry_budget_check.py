import unittest

from neo_retry_budget_check import neo_retry_budget_check


class NeoRetryBudgetCheckTest(unittest.TestCase):
    # 正常系: 上限未満なら ok になることを確認する

    def test_ok_when_attempts_below_limit(self):
        self.assertEqual(neo_retry_budget_check(0, 1), {"ok": True, "problems": []})
        self.assertEqual(neo_retry_budget_check(2, 3), {"ok": True, "problems": []})

    # 異常系: 上限に達した場合の問題と、入力の拒否を確認する

    def test_problem_when_attempts_reach_limit(self):
        self.assertEqual(
            neo_retry_budget_check(3, 3),
            {"ok": False, "problems": ["再試行の上限に達した"]},
        )
        self.assertEqual(
            neo_retry_budget_check(5, 3),
            {"ok": False, "problems": ["再試行の上限に達した"]},
        )

    def test_rejects_out_of_range_inputs(self):
        with self.assertRaises(ValueError):
            neo_retry_budget_check(-1, 3)
        with self.assertRaises(ValueError):
            neo_retry_budget_check(0, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_retry_budget_check(True, 3)
        with self.assertRaises(TypeError):
            neo_retry_budget_check(1, 3.0)


if __name__ == "__main__":
    unittest.main()
