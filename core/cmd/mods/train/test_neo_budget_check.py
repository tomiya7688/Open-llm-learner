import unittest

from neo_budget_check import neo_budget_check


class NeoBudgetCheckTest(unittest.TestCase):
    # 正常系: 予算以下は ok、超えたら問題を一件入れることを確認する

    def test_within_budget_is_ok(self):
        self.assertEqual(neo_budget_check(3, 10), {"ok": True, "problems": []})

    def test_equal_to_budget_is_ok(self):
        self.assertEqual(neo_budget_check(10, 10), {"ok": True, "problems": []})

    def test_over_budget_reports_problem(self):
        self.assertEqual(
            neo_budget_check(11, 10),
            {"ok": False, "problems": ["予算を超えた"]},
        )

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_budget_check(-1, 10)
        with self.assertRaises(ValueError):
            neo_budget_check(0, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_budget_check(True, 10)
        with self.assertRaises(TypeError):
            neo_budget_check(5, 10.0)


if __name__ == "__main__":
    unittest.main()
