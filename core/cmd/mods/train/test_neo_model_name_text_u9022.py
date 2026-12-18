import unittest

from neo_model_name_text_u9022 import neo_model_name_text_u9022


class TestNeoModelNameTextU9022(unittest.TestCase):
    # 正常系: 名前を「モデル: 名前」の形にする
    def test_normal_name(self):
        self.assertEqual(neo_model_name_text_u9022("alpha"), "モデル: alpha")

    # 境界: 1 文字の名前も表示される
    def test_single_char_boundary(self):
        self.assertEqual(neo_model_name_text_u9022("a"), "モデル: a")

    # 境界: 空文字は ValueError になる
    def test_empty_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_model_name_text_u9022("")

    # 型エラー: str 以外は TypeError になる
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_name_text_u9022(3)
        with self.assertRaises(TypeError):
            neo_model_name_text_u9022(None)


if __name__ == "__main__":
    unittest.main()
