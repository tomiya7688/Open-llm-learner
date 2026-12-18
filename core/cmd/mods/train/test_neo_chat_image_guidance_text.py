# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_image_guidance_text import neo_chat_image_guidance_text


class NeoChatImageGuidanceTextTest(unittest.TestCase):
    # 正常系: 強さは「強さ N.N」になる
    def test_guidance_text(self):
        self.assertEqual(neo_chat_image_guidance_text(7.5), "強さ 7.5")

    # 正常系: 小数 1 桁に整形される
    def test_one_decimal_format(self):
        self.assertEqual(neo_chat_image_guidance_text(3.0), "強さ 3.0")

    # 境界: 下限 1.0 は受け入れる
    def test_minimum_boundary(self):
        self.assertEqual(neo_chat_image_guidance_text(1.0), "強さ 1.0")

    # 境界: 上限 20.0 は受け入れる
    def test_maximum_boundary(self):
        self.assertEqual(neo_chat_image_guidance_text(20.0), "強さ 20.0")

    # 値エラー: 下限未満は ValueError
    def test_below_minimum_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_image_guidance_text(0.5)

    # 値エラー: 上限超は ValueError
    def test_above_maximum_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_image_guidance_text(20.5)

    # 型エラー: int は TypeError
    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_guidance_text(5)

    # 型エラー: bool は TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_guidance_text(True)


if __name__ == "__main__":
    unittest.main()
