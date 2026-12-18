# neo_agent_plan_step_count_text（U9200）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"計画の段階数の表示文、0 の扱い、負の値と型の拒否を試験する"}}
import unittest

from neo_agent_plan_step_count_text import neo_agent_plan_step_count_text


class NeoAgentPlanStepCountTextTest(unittest.TestCase):
    # 正常系: 0 は計画なし、1 以上は段階数

    def test_zero_is_no_plan(self):
        self.assertEqual(neo_agent_plan_step_count_text(0), "計画なし")

    def test_one_step_text(self):
        self.assertEqual(neo_agent_plan_step_count_text(1), "1 段階")

    def test_many_steps_text(self):
        self.assertEqual(neo_agent_plan_step_count_text(12), "12 段階")

    # 境界: 0 と 1 の違い

    def test_zero_is_not_counted_as_step(self):
        self.assertNotEqual(neo_agent_plan_step_count_text(0), "0 段階")

    # 範囲外と型エラー

    def test_negative_count_is_rejected(self):
        with self.assertRaises(ValueError):
            neo_agent_plan_step_count_text(-1)

    def test_float_count_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_plan_step_count_text(2.0)

    def test_bool_count_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_plan_step_count_text(False)

    def test_str_count_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_plan_step_count_text("3")


if __name__ == "__main__":
    unittest.main()
