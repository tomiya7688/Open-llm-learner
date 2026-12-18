import unittest

from neo_agent_plan_progress_text import neo_agent_plan_progress_text


class NeoAgentPlanProgressTextTest(unittest.TestCase):
    # 正常系: 完了の段階数を「N/M 段階 完了」にする

    def test_middle_progress(self):
        self.assertEqual(neo_agent_plan_progress_text(2, 5), "2/5 段階 完了")

    def test_zero_done(self):
        self.assertEqual(neo_agent_plan_progress_text(0, 3), "0/3 段階 完了")

    # 境界: 全部完了と全体 1 段階の時

    def test_all_done(self):
        self.assertEqual(neo_agent_plan_progress_text(4, 4), "4/4 段階 完了")

    def test_single_step(self):
        self.assertEqual(neo_agent_plan_progress_text(1, 1), "1/1 段階 完了")

    # 例外系: 範囲外は ValueError

    def test_done_over_total_raises(self):
        with self.assertRaises(ValueError):
            neo_agent_plan_progress_text(6, 5)

    def test_negative_done_raises(self):
        with self.assertRaises(ValueError):
            neo_agent_plan_progress_text(-1, 5)

    def test_total_below_one_raises(self):
        with self.assertRaises(ValueError):
            neo_agent_plan_progress_text(0, 0)

    # 例外系: 型違いは TypeError（bool を含む）

    def test_bool_done_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_plan_progress_text(True, 5)

    def test_float_total_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_plan_progress_text(1, 5.0)

    def test_str_done_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_plan_progress_text("1", 5)


if __name__ == "__main__":
    unittest.main()
