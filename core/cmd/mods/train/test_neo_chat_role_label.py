import unittest

from neo_chat_role_label import neo_chat_role_label


class NeoChatRoleLabelTest(unittest.TestCase):
    # 正常系: 3 つの役割の表示名を確認する

    def test_user_assistant_system_labels(self):
        self.assertEqual(neo_chat_role_label("user"), "利用者")
        self.assertEqual(neo_chat_role_label("assistant"), "モデル")
        self.assertEqual(neo_chat_role_label("system"), "設定")

    # 拒否系: 対応表に無い値と型違いを確認する

    def test_unknown_role_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_role_label("tool")
        with self.assertRaises(ValueError):
            neo_chat_role_label("User")

    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_role_label(None)
        with self.assertRaises(TypeError):
            neo_chat_role_label(0)


if __name__ == "__main__":
    unittest.main()
