import unittest

from neo_chat_stop_button_label import neo_chat_stop_button_label


class TestNeoChatStopButtonLabel(unittest.TestCase):
    # 正常系: 3 つの状態が仕様通りの表示文になる
    def test_known_states(self):
        self.assertEqual(neo_chat_stop_button_label("idle"), "待機")
        self.assertEqual(neo_chat_stop_button_label("running"), "生成中")
        self.assertEqual(neo_chat_stop_button_label("stopping"), "停止中")

    # 境界: 大文字・空文字・仕様外の語は ValueError
    def test_unknown_states_raise_value_error(self):
        for value in ("", "Idle", "stopped", "done "):
            with self.assertRaises(ValueError):
                neo_chat_stop_button_label(value)

    # 型エラー: None・int・bytes は TypeError
    def test_type_errors(self):
        for value in (None, 1, b"idle"):
            with self.assertRaises(TypeError):
                neo_chat_stop_button_label(value)


if __name__ == "__main__":
    unittest.main()
