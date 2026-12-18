# 判断: 純粋関数の試験。副作用なし。
import unittest

from neo_chat_theme_label import neo_chat_theme_label


class NeoChatThemeLabelTest(unittest.TestCase):
    # 試験: 3 つの値が表示名に変わる
    def test_labels(self):
        self.assertEqual(neo_chat_theme_label("light"), "ライト")
        self.assertEqual(neo_chat_theme_label("dark"), "ダーク")
        self.assertEqual(neo_chat_theme_label("system"), "システム")

    # 試験: str 以外は TypeError
    def test_type_error(self):
        for bad in (None, 1, b"dark", ["dark"]):
            with self.assertRaises(TypeError):
                neo_chat_theme_label(bad)

    # 試験: 範囲外の str は ValueError
    def test_value_error(self):
        for bad in ("", "Dark", "blue"):
            with self.assertRaises(ValueError):
                neo_chat_theme_label(bad)


if __name__ == "__main__":
    unittest.main()
