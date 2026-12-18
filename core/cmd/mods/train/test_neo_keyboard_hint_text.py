import unittest

from neo_keyboard_hint_text import neo_keyboard_hint_text


class NeoKeyboardHintTextTest(unittest.TestCase):
    # 正常系: 案内文の形を確認する

    def test_builds_hint_text(self):
        self.assertEqual(neo_keyboard_hint_text("保存"), "ショートカット: 保存")
        self.assertEqual(neo_keyboard_hint_text("Ctrl+Enter で実行"), "ショートカット: Ctrl+Enter で実行")

    def test_trims_surrounding_spaces(self):
        self.assertEqual(neo_keyboard_hint_text("  実行  "), "ショートカット: 実行")

    # 拒否系: 空の操作名と型違いを確認する

    def test_rejects_empty_or_blank_name(self):
        for name in ("", "   "):
            with self.assertRaises(ValueError):
                neo_keyboard_hint_text(name)

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            neo_keyboard_hint_text(None)
        with self.assertRaises(TypeError):
            neo_keyboard_hint_text(1)


if __name__ == "__main__":
    unittest.main()
