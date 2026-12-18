# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_mode_label import neo_chat_mode_label


class TestNeoChatModeLabel(unittest.TestCase):
    # 正常系: 3 つの方式を表示名にする
    def test_normal(self):
        self.assertEqual(neo_chat_mode_label("light"), "軽量")
        self.assertEqual(neo_chat_mode_label("balanced"), "標準")
        self.assertEqual(neo_chat_mode_label("full"), "全力")

    # 境界: 大文字や前後の空白は別の値として ValueError にする
    def test_boundary_value_error(self):
        for bad in ("", "Light", " full", "unknown"):
            with self.assertRaises(ValueError):
                neo_chat_mode_label(bad)

    # 型エラー: str 以外は TypeError
    def test_type_error(self):
        for bad in (None, 1, b"full"):
            with self.assertRaises(TypeError):
                neo_chat_mode_label(bad)


if __name__ == "__main__":
    unittest.main()
