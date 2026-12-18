import unittest

from neo_empty_message_text import neo_empty_message_text


class NeoEmptyMessageTextTest(unittest.TestCase):
    # 正常系: 各種類の案内文になることを確認する

    def test_maps_each_kind_to_message(self):
        self.assertEqual(neo_empty_message_text("models"), "モデルがありません")
        self.assertEqual(neo_empty_message_text("datasets"), "データセットがありません")
        self.assertEqual(neo_empty_message_text("chats"), "チャットがありません")

    # 拒否系: 表に無い種類と型違いを確認する

    def test_rejects_unknown_kind(self):
        with self.assertRaises(ValueError):
            neo_empty_message_text("files")
        with self.assertRaises(ValueError):
            neo_empty_message_text("Models")

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            neo_empty_message_text(None)


if __name__ == "__main__":
    unittest.main()
