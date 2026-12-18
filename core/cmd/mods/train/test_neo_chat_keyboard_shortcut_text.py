# neo_chat_keyboard_shortcut_text（U9311）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"neo_chat_keyboard_shortcut_text の表示文と拒否する入力を試験する"}
import unittest

from neo_chat_keyboard_shortcut_text import neo_chat_keyboard_shortcut_text


class NeoChatKeyboardShortcutTextTest(unittest.TestCase):
    # {"責務":{"NeoChatKeyboardShortcutTextTest":"表示文の作成と型・空白の拒否を試験する"}}

    # 試験名: 前後の空白を取って表示文にする
    def test_trims_and_formats(self):
        self.assertEqual(neo_chat_keyboard_shortcut_text("  Ctrl+S  "), "キー: Ctrl+S")

    # 試験名: 空白だけは値エラーにする
    def test_blank_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_keyboard_shortcut_text("   ")

    # 試験名: str 以外は型エラーにする
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_keyboard_shortcut_text(1)


if __name__ == "__main__":
    unittest.main()
