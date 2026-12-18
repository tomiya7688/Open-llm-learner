import unittest

from neo_model_size_label import neo_model_size_label


class TestNeoModelSizeLabel(unittest.TestCase):
    # 正常系: MB の大きさは「N.N MB」になる
    def test_mb_label(self):
        self.assertEqual(neo_model_size_label(512 * 1024 ** 2), "512.0 MB")

    # 正常系: GB の大きさは「N.N GB」になる
    def test_gb_label(self):
        self.assertEqual(neo_model_size_label(3 * 1024 ** 3 // 2), "1.5 GB")

    # 境界: 0 は「0.0 MB」、1 GB ちょうどは「1.0 GB」になる
    def test_boundary(self):
        self.assertEqual(neo_model_size_label(0), "0.0 MB")
        self.assertEqual(neo_model_size_label(1024 ** 3), "1.0 GB")

    # 境界: 小数第1位は .5 を切り上げる（0.25 MB → 0.3 MB、偶数丸めの 0.2 にしない）
    def test_round_half_up(self):
        self.assertEqual(neo_model_size_label(1024 ** 2 // 4), "0.3 MB")

    # 境界: 負の値は ValueError になる
    def test_negative_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_model_size_label(-1)

    # 型エラー: int 以外（bool を含む）は TypeError になる
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_size_label(1.5)
        with self.assertRaises(TypeError):
            neo_model_size_label(True)


if __name__ == "__main__":
    unittest.main()
