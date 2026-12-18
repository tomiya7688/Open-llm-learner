import unittest

from neo_agent_plan_title_text import neo_agent_plan_title_text


class NeoAgentPlanTitleTextTest(unittest.TestCase):
    # 正常系: 前後の空白を取り、「計画: 名前」の形にすることを確認する

    def test_builds_label_with_trimmed_name(self):
        self.assertEqual(neo_agent_plan_title_text("  週次計画 "), "計画: 週次計画")
        self.assertEqual(neo_agent_plan_title_text("A"), "計画: A")

    # 異常系: 空白だけの名前は ValueError にする

    def test_blank_title_raises_value_error(self):
        for title in ["", "   "]:
            with self.subTest(title=title):
                with self.assertRaises(ValueError):
                    neo_agent_plan_title_text(title)

    # 型エラー: str 以外は TypeError にする

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_agent_plan_title_text(None)
        with self.assertRaises(TypeError):
            neo_agent_plan_title_text(1)


if __name__ == "__main__":
    unittest.main()
