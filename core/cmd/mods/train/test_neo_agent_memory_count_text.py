import unittest

from neo_agent_memory_count_text import neo_agent_memory_count_text


class NeoAgentMemoryCountTextTest(unittest.TestCase):
    # 正常系: 件数を「記憶 N 件」の形にすることを確認する

    def test_text_for_counts(self):
        self.assertEqual(neo_agent_memory_count_text(0), "記憶 0 件")
        self.assertEqual(neo_agent_memory_count_text(12), "記憶 12 件")

    # 境界: 負の件数は ValueError にする

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_agent_memory_count_text(-1)

    # 型エラー: int 以外（bool を含む）は TypeError にする

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_agent_memory_count_text(True)
        with self.assertRaises(TypeError):
            neo_agent_memory_count_text("3")
        with self.assertRaises(TypeError):
            neo_agent_memory_count_text(1.0)


if __name__ == "__main__":
    unittest.main()
