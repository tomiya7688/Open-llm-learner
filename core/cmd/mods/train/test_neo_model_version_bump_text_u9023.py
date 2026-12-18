import unittest

from neo_model_version_bump_text_u9023 import neo_model_version_bump_text_u9023


class TestNeoModelVersionBumpTextU9023(unittest.TestCase):
    # 正常系: 版を 1 つ進めて表示する
    def test_normal_version(self):
        self.assertEqual(neo_model_version_bump_text_u9023(1), "版 2")
        self.assertEqual(neo_model_version_bump_text_u9023(9), "版 10")

    # 境界: 下限の 1 は受け付けられ、0 は ValueError になる
    def test_lower_boundary(self):
        self.assertEqual(neo_model_version_bump_text_u9023(1), "版 2")
        with self.assertRaises(ValueError):
            neo_model_version_bump_text_u9023(0)

    # 境界: 負の値は ValueError になる
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_model_version_bump_text_u9023(-1)

    # 型エラー: int 以外と bool は TypeError になる
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_version_bump_text_u9023("1")
        with self.assertRaises(TypeError):
            neo_model_version_bump_text_u9023(1.0)
        with self.assertRaises(TypeError):
            neo_model_version_bump_text_u9023(True)


if __name__ == "__main__":
    unittest.main()
