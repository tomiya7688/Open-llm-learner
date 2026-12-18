# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_image_count_text import neo_chat_image_count_text


class NeoChatImageCountTextTest(unittest.TestCase):
    # 正常系: 0 件は「画像なし」
    def test_zero_is_no_image_text(self):
        self.assertEqual(neo_chat_image_count_text(0), "画像なし")

    # 正常系: 1 件以上は「画像 N 枚」
    def test_positive_count_text(self):
        self.assertEqual(neo_chat_image_count_text(1), "画像 1 枚")
        self.assertEqual(neo_chat_image_count_text(16), "画像 16 枚")

    # 境界: 大きな件数も同じ形式で表示する
    def test_large_count_text(self):
        self.assertEqual(neo_chat_image_count_text(1000), "画像 1000 枚")

    # 値エラー: 負の件数は ValueError
    def test_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_image_count_text(-1)

    # 型エラー: float は TypeError
    def test_float_count_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_count_text(1.0)

    # 型エラー: bool は int として扱わず TypeError
    def test_bool_count_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_count_text(True)

    # 型エラー: None は TypeError
    def test_none_count_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_count_text(None)


if __name__ == "__main__":
    unittest.main()
