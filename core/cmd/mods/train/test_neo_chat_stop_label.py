import unittest

from neo_chat_stop_label import neo_chat_stop_label


class TestNeoChatStopLabel(unittest.TestCase):
    # 正常系: 3 つの状態が仕様通りの表示文になる
    def test_known_states(self):
        self.assertEqual(neo_chat_stop_label("running"), "生成中")
        self.assertEqual(neo_chat_stop_label("stopped"), "停止した")
        self.assertEqual(neo_chat_stop_label("done"), "完了")

    # 境界: 大文字・空文字・似た語は仕様外として ValueError
    def test_unknown_states_raise_value_error(self):
        for value in ("", "Running", "idle", "done "):
            with self.assertRaises(ValueError):
                neo_chat_stop_label(value)

    # 型エラー: None・int・bytes は TypeError
    def test_type_errors(self):
        for value in (None, 1, b"done"):
            with self.assertRaises(TypeError):
                neo_chat_stop_label(value)


if __name__ == "__main__":
    unittest.main()
