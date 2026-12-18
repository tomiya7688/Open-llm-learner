# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_keep_alive_text import neo_chat_keep_alive_text


class NeoChatKeepAliveTextTest(unittest.TestCase):
    # 正常系: 120 秒は 2 分間保持
    def test_minutes(self):
        self.assertEqual(neo_chat_keep_alive_text(120), "2 分間保持")

    # 境界: 0 秒と 59 秒は「すぐ解放」、60 秒は「1 分間保持」
    def test_boundary(self):
        self.assertEqual(neo_chat_keep_alive_text(0), "すぐ解放")
        self.assertEqual(neo_chat_keep_alive_text(59), "すぐ解放")
        self.assertEqual(neo_chat_keep_alive_text(60), "1 分間保持")

    # 境界: 分は切り捨てる（119 秒は 1 分間保持）
    def test_floor_minutes(self):
        self.assertEqual(neo_chat_keep_alive_text(119), "1 分間保持")

    # 型エラー: 文字列、None、float、bool は TypeError
    def test_type_error(self):
        for value in ["60", None, 60.0, True]:
            with self.assertRaises(TypeError):
                neo_chat_keep_alive_text(value)

    # 境界: 負の値は ValueError
    def test_negative_raises(self):
        with self.assertRaises(ValueError):
            neo_chat_keep_alive_text(-1)


if __name__ == "__main__":
    unittest.main()
