# neo_chat_image_resolution_text（U9313）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"neo_chat_image_resolution_text の文字列化と拒否する入力を試験する"}
import unittest

from neo_chat_image_resolution_text import neo_chat_image_resolution_text


class NeoChatImageResolutionTextTest(unittest.TestCase):
    # {"責務":{"NeoChatImageResolutionTextTest":"幅×高さの文字列化と拒否する入力を試験する"}}

    # 試験名: 幅×高さの文字列にする
    def test_formats_width_and_height(self):
        self.assertEqual(neo_chat_image_resolution_text(1920, 1080), "1920×1080")

    # 試験名: 0 以下は値エラーにする
    def test_zero_or_less_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_image_resolution_text(0, 10)

    # 試験名: bool と非 int は型エラーにする
    def test_bool_and_non_int_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_resolution_text(True, 10)
        with self.assertRaises(TypeError):
            neo_chat_image_resolution_text("10", 10)


if __name__ == "__main__":
    unittest.main()
