import unittest

from neo_trial_budget_check import neo_trial_budget_check


class NeoTrialBudgetCheckTest(unittest.TestCase):
    # 正常系: 上限以下なら ok になることを確認する

    def test_ok_when_within_limit(self):
        self.assertEqual(neo_trial_budget_check(0, 1), {"ok": True, "problems": []})
        self.assertEqual(neo_trial_budget_check(5, 5), {"ok": True, "problems": []})

    # 拒否系: 上限超過と範囲外・型違いを確認する

    def test_reports_over_limit(self):
        self.assertEqual(
            neo_trial_budget_check(6, 5),
            {"ok": False, "problems": ["試行の上限超過"]},
        )

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_trial_budget_check(-1, 5)
        with self.assertRaises(ValueError):
            neo_trial_budget_check(1, 0)

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_trial_budget_check(True, 5)
        with self.assertRaises(TypeError):
            neo_trial_budget_check(1, 5.0)


if __name__ == "__main__":
    unittest.main()
