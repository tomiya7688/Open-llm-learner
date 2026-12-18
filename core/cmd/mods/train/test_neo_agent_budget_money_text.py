# 判断: 純粋関数。副作用なし。
# 試験: neo_agent_budget_money_text の正常系・境界・エラーを確認する
import unittest
from neo_agent_budget_money_text import neo_agent_budget_money_text


class TestNeoAgentBudgetMoneyText(unittest.TestCase):
    # 小数第 2 位までの表示文字列にする
    def test_formats_two_decimals(self):
        self.assertEqual(neo_agent_budget_money_text(12.5), "残り 12.50 ドル")

    # 0.0 は正常
    def test_zero_is_ok(self):
        self.assertEqual(neo_agent_budget_money_text(0.0), "残り 0.00 ドル")

    # 負は ValueError
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_agent_budget_money_text(-0.01)

    # int は TypeError
    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_budget_money_text(3)

    # bool は TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_budget_money_text(True)


if __name__ == "__main__":
    unittest.main()
