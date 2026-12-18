import unittest

from neo_tool_timeout_label import neo_tool_timeout_label


class NeoToolTimeoutLabelTest(unittest.TestCase):
    # 正常系: タイムアウト秒数の表示を確認する

    def test_shows_seconds(self):
        self.assertEqual(neo_tool_timeout_label(1), "タイムアウト 1 秒")
        self.assertEqual(neo_tool_timeout_label(60), "タイムアウト 60 秒")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_below_one(self):
        with self.assertRaises(ValueError):
            neo_tool_timeout_label(0)
        with self.assertRaises(ValueError):
            neo_tool_timeout_label(-5)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_tool_timeout_label(True)
        with self.assertRaises(TypeError):
            neo_tool_timeout_label(1.5)
        with self.assertRaises(TypeError):
            neo_tool_timeout_label("10")


if __name__ == "__main__":
    unittest.main()
