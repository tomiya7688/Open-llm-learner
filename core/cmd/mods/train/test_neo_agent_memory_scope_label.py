import unittest

from neo_agent_memory_scope_label import neo_agent_memory_scope_label


class NeoAgentMemoryScopeLabelTest(unittest.TestCase):
    # 正常系: 3 つの範囲をそれぞれの表示名に変えることを確認する

    def test_maps_each_scope_to_label(self):
        self.assertEqual(neo_agent_memory_scope_label("session"), "セッション")
        self.assertEqual(neo_agent_memory_scope_label("project"), "プロジェクト")
        self.assertEqual(neo_agent_memory_scope_label("global"), "全体")

    # 異常系: 範囲にない値は ValueError にする（大文字や空白も含む）

    def test_unknown_scope_raises_value_error(self):
        for scope in ["", "Session", " global", "user"]:
            with self.subTest(scope=scope):
                with self.assertRaises(ValueError):
                    neo_agent_memory_scope_label(scope)

    # 型エラー: str 以外は TypeError にする

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_agent_memory_scope_label(None)
        with self.assertRaises(TypeError):
            neo_agent_memory_scope_label(["session"])


if __name__ == "__main__":
    unittest.main()
