# 判断: 純粋関数。副作用なし。
# 試験: neo_agent_budget_money_check の正常系・境界・エラーを確認する
import unittest
from neo_agent_budget_money_check import neo_agent_budget_money_check


class TestNeoAgentBudgetMoneyCheck(unittest.TestCase):
    # 正の値は ok
    def test_positive_is_ok(self):
        self.assertEqual(neo_agent_budget_money_check(5.0), {"ok": True, "problems": []})

    # 0.0 は境界として ok
    def test_zero_is_ok(self):
        self.assertEqual(neo_agent_budget_money_check(0.0), {"ok": True, "problems": []})

    # 負は ok が false で problems に入る
    def test_negative_reports_problem(self):
        result = neo_agent_budget_money_check(-1.0)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # int は TypeError
    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_budget_money_check(0)

    # bool は TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_budget_money_check(False)


if __name__ == "__main__":
    unittest.main()
