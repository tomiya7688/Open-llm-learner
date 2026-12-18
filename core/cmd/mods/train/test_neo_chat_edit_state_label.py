import unittest

from neo_chat_edit_state_label import neo_chat_edit_state_label


class TestNeoChatEditStateLabel(unittest.TestCase):
    # 正常系: 3 つの状態が表示名になる
    def test_known_states(self):
        self.assertEqual(neo_chat_edit_state_label("none"), "編集なし")
        self.assertEqual(neo_chat_edit_state_label("editing"), "編集中")
        self.assertEqual(neo_chat_edit_state_label("saved"), "保存済み")

    # 境界: 大文字・空文字・仕様外の語は ValueError
    def test_unknown_states_raise_value_error(self):
        for value in ("", "Editing", "draft", "saved "):
            with self.assertRaises(ValueError):
                neo_chat_edit_state_label(value)

    # 型エラー: None・int・bytes は TypeError
    def test_type_errors(self):
        for value in (None, 1, b"saved"):
            with self.assertRaises(TypeError):
                neo_chat_edit_state_label(value)


if __name__ == "__main__":
    unittest.main()
