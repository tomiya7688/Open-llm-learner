import unittest

from neo_agent_handoff_text import neo_agent_handoff_text


class NeoAgentHandoffTextTest(unittest.TestCase):
    # 正常系: 段階と要約から引き継ぎ文を作ることを確認する

    def test_text_for_summary_and_stage(self):
        self.assertEqual(
            neo_agent_handoff_text("調査を終えた", 2),
            "段階 2 で引き継ぎ: 調査を終えた",
        )
        self.assertEqual(neo_agent_handoff_text("開始", 0), "段階 0 で引き継ぎ: 開始")

    # 拒否系: 空の要約と負の段階は ValueError にする

    def test_rejects_empty_summary_and_negative_stage(self):
        with self.assertRaises(ValueError):
            neo_agent_handoff_text("", 1)
        with self.assertRaises(ValueError):
            neo_agent_handoff_text("   ", 1)
        with self.assertRaises(ValueError):
            neo_agent_handoff_text("要約", -1)

    # 型エラー: 型違い（bool を含む）は TypeError にする

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_agent_handoff_text(None, 1)
        with self.assertRaises(TypeError):
            neo_agent_handoff_text("要約", True)
        with self.assertRaises(TypeError):
            neo_agent_handoff_text("要約", "1")


if __name__ == "__main__":
    unittest.main()
