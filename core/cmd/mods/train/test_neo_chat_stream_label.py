import unittest

from neo_chat_stream_label import neo_chat_stream_label


class NeoChatStreamLabelTest(unittest.TestCase):
    # 正常系: 4 つの状態がそれぞれの表示ラベルになることを確認する

    def test_maps_each_state_to_label(self):
        self.assertEqual(neo_chat_stream_label("waiting"), "待機中")
        self.assertEqual(neo_chat_stream_label("streaming"), "生成中")
        self.assertEqual(neo_chat_stream_label("done"), "完了")
        self.assertEqual(neo_chat_stream_label("error"), "失敗")

    # 拒否系: 未知の語と型違いを確認する

    def test_rejects_unknown_state(self):
        with self.assertRaises(ValueError):
            neo_chat_stream_label("idle")
        with self.assertRaises(ValueError):
            neo_chat_stream_label("")

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_chat_stream_label(None)
        with self.assertRaises(TypeError):
            neo_chat_stream_label(1)


if __name__ == "__main__":
    unittest.main()
