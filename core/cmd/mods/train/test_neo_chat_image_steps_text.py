# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_image_steps_text import neo_chat_image_steps_text


class NeoChatImageStepsTextTest(unittest.TestCase):
    # 正常系: 手数は「手数 N」になる
    def test_steps_text(self):
        self.assertEqual(neo_chat_image_steps_text(20), "手数 20")

    # 境界: 下限 1 は受け入れる
    def test_minimum_boundary(self):
        self.assertEqual(neo_chat_image_steps_text(1), "手数 1")

    # 境界: 上限 100 は受け入れる
    def test_maximum_boundary(self):
        self.assertEqual(neo_chat_image_steps_text(100), "手数 100")

    # 値エラー: 下限未満は ValueError
    def test_below_minimum_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_image_steps_text(0)

    # 値エラー: 上限超は ValueError
    def test_above_maximum_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_image_steps_text(101)

    # 型エラー: float は TypeError
    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_steps_text(20.0)

    # 型エラー: bool は TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_steps_text(True)


if __name__ == "__main__":
    unittest.main()
