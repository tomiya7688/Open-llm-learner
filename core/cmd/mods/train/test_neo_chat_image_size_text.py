# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_image_size_text import neo_chat_image_size_text


class NeoChatImageSizeTextTest(unittest.TestCase):
    # 正常系: 1 KB 相当は KB 表示
    def test_kilobyte_display(self):
        self.assertEqual(neo_chat_image_size_text(1536), "1.5 KB")

    # 境界: 0 バイトは 0.0 KB
    def test_zero_bytes(self):
        self.assertEqual(neo_chat_image_size_text(0), "0.0 KB")

    # 境界: 1 MB ちょうどは MB 表示
    def test_exactly_one_megabyte_is_mb(self):
        self.assertEqual(neo_chat_image_size_text(1024 * 1024), "1.0 MB")

    # 境界: 1 MB 未満は KB 表示のまま
    def test_just_below_one_megabyte_is_kb(self):
        self.assertEqual(neo_chat_image_size_text(1024 * 1024 - 1), "1024.0 KB")

    # 正常系: 1 MB 以上は MB 表示で小数 1 桁
    def test_megabyte_display(self):
        self.assertEqual(neo_chat_image_size_text(int(2.5 * 1024 * 1024)), "2.5 MB")

    # 型エラー: float なら TypeError
    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_size_text(1.0)

    # 型エラー: bool なら TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_size_text(True)

    # 値エラー: 負の大きさは ValueError
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_image_size_text(-1)


if __name__ == "__main__":
    unittest.main()
