# 判断: 純粋関数の試験。副作用なし。
import unittest

from neo_chat_font_size_text import neo_chat_font_size_text


class NeoChatFontSizeTextTest(unittest.TestCase):
    # 試験: 境界値を含む範囲内の値が表示文字列になる
    def test_text(self):
        self.assertEqual(neo_chat_font_size_text(10), "文字 10 点")
        self.assertEqual(neo_chat_font_size_text(16), "文字 16 点")
        self.assertEqual(neo_chat_font_size_text(28), "文字 28 点")

    # 試験: bool と非 int は TypeError
    def test_type_error(self):
        for bad in (True, False, 16.0, "16", None):
            with self.assertRaises(TypeError):
                neo_chat_font_size_text(bad)

    # 試験: 範囲外は ValueError
    def test_value_error(self):
        for bad in (9, 29, 0, -1):
            with self.assertRaises(ValueError):
                neo_chat_font_size_text(bad)


if __name__ == "__main__":
    unittest.main()
