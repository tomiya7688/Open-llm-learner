# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_image_negative_text import neo_chat_image_negative_text


class NeoChatImageNegativeTextTest(unittest.TestCase):
    # 正常系: 空文字は「否定なし」
    def test_empty_is_none(self):
        self.assertEqual(neo_chat_image_negative_text(""), "否定なし")

    # 正常系: 短い文字列はそのまま「否定: 文字」になる
    def test_short_text(self):
        self.assertEqual(neo_chat_image_negative_text("ぼやけ"), "否定: ぼやけ")

    # 境界: ちょうど 40 文字は全部表示される
    def test_exactly_preview_length(self):
        self.assertEqual(neo_chat_image_negative_text("a" * 40), "否定: " + "a" * 40)

    # 境界: 41 文字は先頭 40 文字だけ表示される
    def test_truncates_to_40_characters(self):
        self.assertEqual(neo_chat_image_negative_text("b" * 41), "否定: " + "b" * 40)

    # 型エラー: None は TypeError
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_negative_text(None)

    # 型エラー: int は TypeError
    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_negative_text(1)


if __name__ == "__main__":
    unittest.main()
