# neo_agent_step_order_text（U9246）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"手順の数の文言、0 件の扱い、型と範囲の検査を試験する"}}
import unittest

from neo_agent_step_order_text import neo_agent_step_order_text


class NeoAgentStepOrderTextTest(unittest.TestCase):
    # 正常系: 1 件以上は「手順 N 件」、0 件は「手順なし」

    def test_one_step(self):
        self.assertEqual(neo_agent_step_order_text(1), "手順 1 件")

    def test_many_steps(self):
        self.assertEqual(neo_agent_step_order_text(12), "手順 12 件")

    def test_zero_steps_is_none_text(self):
        self.assertEqual(neo_agent_step_order_text(0), "手順なし")

    # 型違いは TypeError（bool は拒否）

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_step_order_text(None)

    def test_float_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_step_order_text(1.0)

    def test_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_step_order_text(True)

    # 範囲外は ValueError

    def test_negative_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_agent_step_order_text(-1)


if __name__ == "__main__":
    unittest.main()
