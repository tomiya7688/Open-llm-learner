import unittest

from neo_message_role_label import neo_message_role_label


class NeoMessageRoleLabelTest(unittest.TestCase):
    # 正常系: 3 種の役割が表示名に変わることを確認する

    def test_maps_three_roles(self):
        self.assertEqual(neo_message_role_label("system"), "システム")
        self.assertEqual(neo_message_role_label("user"), "利用者")
        self.assertEqual(neo_message_role_label("assistant"), "モデル")

    # 拒否系: 未知の値と型違いを確認する

    def test_rejects_unknown_role(self):
        with self.assertRaises(ValueError):
            neo_message_role_label("tool")
        with self.assertRaises(ValueError):
            neo_message_role_label("User")

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_message_role_label(None)
        with self.assertRaises(TypeError):
            neo_message_role_label(1)


if __name__ == "__main__":
    unittest.main()
