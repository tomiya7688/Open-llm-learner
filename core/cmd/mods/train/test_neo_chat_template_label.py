import unittest

from neo_chat_template_label import neo_chat_template_label


class NeoChatTemplateLabelTest(unittest.TestCase):
    # 正常系: 3 つのテンプレート名がそれぞれの表示名になることを確認する

    def test_maps_known_templates(self):
        self.assertEqual(neo_chat_template_label("chatml"), "ChatML")
        self.assertEqual(neo_chat_template_label("llama"), "Llama 形式")
        self.assertEqual(neo_chat_template_label("plain"), "そのまま")

    # 拒否系: 表に無い値と型違いを確認する

    def test_rejects_unknown_template(self):
        with self.assertRaises(ValueError):
            neo_chat_template_label("alpaca")
        with self.assertRaises(ValueError):
            neo_chat_template_label("ChatML")

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_chat_template_label(1)
        with self.assertRaises(TypeError):
            neo_chat_template_label(None)


if __name__ == "__main__":
    unittest.main()
