import unittest

from neo_chat_role_text import neo_chat_role_text


# 正常系の試験
class TestNeoChatRoleText(unittest.TestCase):
    # user は「あなた」になる
    def test_user(self):
        self.assertEqual(neo_chat_role_text("user"), "あなた")

    # assistant は「アシスタント」になる
    def test_assistant(self):
        self.assertEqual(neo_chat_role_text("assistant"), "アシスタント")

    # system は「システム」になる
    def test_system(self):
        self.assertEqual(neo_chat_role_text("system"), "システム")

    # 戻り値は str
    def test_returns_str(self):
        self.assertIsInstance(neo_chat_role_text("user"), str)

    # 3 つの表示名はすべて異なる
    def test_labels_distinct(self):
        labels = {neo_chat_role_text(r) for r in ("user", "assistant", "system")}
        self.assertEqual(len(labels), 3)

    # 表示名は空でない
    def test_labels_not_empty(self):
        for role in ("user", "assistant", "system"):
            self.assertTrue(neo_chat_role_text(role))

    # 同じ入力には同じ結果を返す
    def test_deterministic(self):
        self.assertEqual(neo_chat_role_text("system"), neo_chat_role_text("system"))

    # 表示名に英語の役割名は含まれない
    def test_label_has_no_english_role_name(self):
        for role in ("user", "assistant", "system"):
            self.assertNotIn(role, neo_chat_role_text(role))


# 異常系の試験
class TestNeoChatRoleTextErrors(unittest.TestCase):
    # 大文字の User は ValueError（大文字小文字を区別する）
    def test_uppercase_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_role_text("User")

    # 未知の役割 admin は ValueError
    def test_unknown_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_role_text("admin")

    # 空文字は ValueError
    def test_empty_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_role_text("")

    # 前後に空白があると ValueError
    def test_surrounding_space_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_role_text(" user")

    # None は TypeError
    def test_none_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_role_text(None)

    # 整数は TypeError
    def test_int_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_role_text(1)

    # bytes は TypeError
    def test_bytes_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_role_text(b"user")

    # list は TypeError
    def test_list_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_role_text(["user"])


if __name__ == "__main__":
    unittest.main()
