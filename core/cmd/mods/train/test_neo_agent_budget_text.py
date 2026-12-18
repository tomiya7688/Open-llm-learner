import unittest

from neo_agent_budget_text import neo_agent_budget_text


class NeoAgentBudgetTextTest(unittest.TestCase):
    # 正常系: 残りの予算を小数 2 桁の「残り N.NN」にする

    def test_typical_value(self):
        self.assertEqual(neo_agent_budget_text(1.5), "残り 1.50")

    def test_rounds_to_two_digits(self):
        self.assertEqual(neo_agent_budget_text(2.345), "残り 2.35")

    def test_int_value_accepted(self):
        self.assertEqual(neo_agent_budget_text(3), "残り 3.00")

    # 境界: 0 は有効な値、負は拒否

    def test_zero_budget(self):
        self.assertEqual(neo_agent_budget_text(0.0), "残り 0.00")

    def test_negative_raises(self):
        with self.assertRaises(ValueError):
            neo_agent_budget_text(-0.01)

    def test_nan_raises(self):
        with self.assertRaises(ValueError):
            neo_agent_budget_text(float("nan"))

    def test_infinity_raises(self):
        with self.assertRaises(ValueError):
            neo_agent_budget_text(float("inf"))

    # 例外系: 型違いは TypeError（bool と文字列を含む）

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_budget_text(True)

    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_budget_text("1.0")


if __name__ == "__main__":
    unittest.main()
