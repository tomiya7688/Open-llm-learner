import unittest

from neo_model_version_text import neo_model_version_text


class TestNeoModelVersionText(unittest.TestCase):
    # 正常系: 版番号に「v」を付けた文字列になる
    def test_normal_version(self):
        self.assertEqual(neo_model_version_text(3), "v3")

    # 境界: 最小の 1 は「v1」になり、0 は ValueError になる
    def test_boundary_version(self):
        self.assertEqual(neo_model_version_text(1), "v1")
        with self.assertRaises(ValueError):
            neo_model_version_text(0)

    # 境界: 負の値は ValueError になる
    def test_negative_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_model_version_text(-1)

    # 型エラー: int 以外（bool を含む）は TypeError になる
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_version_text("3")
        with self.assertRaises(TypeError):
            neo_model_version_text(True)
        with self.assertRaises(TypeError):
            neo_model_version_text(2.0)


if __name__ == "__main__":
    unittest.main()
