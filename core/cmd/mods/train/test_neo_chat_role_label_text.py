import unittest

from neo_chat_role_label_text import chat_role_label_text


class ChatRoleLabelTextTest(unittest.TestCase):
    # 正常系: 各発話者コードの表示名を確認する

    def test_user_label(self):
        self.assertEqual(chat_role_label_text("user"), "あなた")

    def test_assistant_label(self):
        self.assertEqual(chat_role_label_text("assistant"), "アシスタント")

    def test_system_label(self):
        self.assertEqual(chat_role_label_text("system"), "システム")

    def test_returns_str(self):
        self.assertIsInstance(chat_role_label_text("user"), str)

    def test_labels_are_nonempty(self):
        for role in ("user", "assistant", "system"):
            self.assertTrue(chat_role_label_text(role))

    def test_labels_are_distinct(self):
        labels = {chat_role_label_text(r) for r in ("user", "assistant", "system")}
        self.assertEqual(len(labels), 3)

    def test_output_has_no_internal_code(self):
        for role in ("user", "assistant", "system"):
            self.assertNotIn(role, chat_role_label_text(role))

    def test_same_input_gives_same_output(self):
        self.assertEqual(chat_role_label_text("system"), chat_role_label_text("system"))

    # 異常系: 未知の値と型違いを確認する

    def test_unknown_code_raises_value_error(self):
        with self.assertRaises(ValueError):
            chat_role_label_text("tool")

    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            chat_role_label_text("")

    def test_uppercase_code_raises_value_error(self):
        with self.assertRaises(ValueError):
            chat_role_label_text("User")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            chat_role_label_text(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            chat_role_label_text(1)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            chat_role_label_text(True)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            chat_role_label_text(b"user")

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            chat_role_label_text(["user"])


if __name__ == "__main__":
    unittest.main()
