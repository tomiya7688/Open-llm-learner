import unittest

from neo_context_budget_check import neo_context_budget_check


class NeoContextBudgetCheckTest(unittest.TestCase):
    # 正常系: 0.8 倍以下は ok、超えたら problems を確認する

    def test_at_or_below_eighty_percent_is_ok(self):
        self.assertEqual(neo_context_budget_check(0, 10), {"ok": True, "problems": []})
        self.assertEqual(neo_context_budget_check(8, 10), {"ok": True, "problems": []})

    def test_over_eighty_percent_reports_near_limit(self):
        self.assertEqual(
            neo_context_budget_check(9, 10),
            {"ok": False, "problems": ["文脈の上限に近い"]},
        )

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_used_and_small_limit(self):
        with self.assertRaises(ValueError):
            neo_context_budget_check(-1, 10)
        with self.assertRaises(ValueError):
            neo_context_budget_check(1, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_context_budget_check(True, 10)
        with self.assertRaises(TypeError):
            neo_context_budget_check(1, 10.0)


if __name__ == "__main__":
    unittest.main()
