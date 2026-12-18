import unittest

from neo_grad_accum_text import grad_accum_text


# 試験: 実効バッチの表示を確かめる
class TestGradAccumText(unittest.TestCase):
    # 正常系: 累積回数と幅の積を表示する
    def test_product(self):
        self.assertEqual(grad_accum_text(4, 8), "実効バッチ 32")

    # 境界: 両方とも 1 のときは 1 を表示する
    def test_minimum(self):
        self.assertEqual(grad_accum_text(1, 1), "実効バッチ 1")

    # 範囲外: どちらかが 1 未満なら ValueError
    def test_out_of_range(self):
        with self.assertRaises(ValueError):
            grad_accum_text(0, 8)
        with self.assertRaises(ValueError):
            grad_accum_text(4, 0)

    # 型エラー: int 以外（bool、float、文字列）は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            grad_accum_text(True, 8)
        with self.assertRaises(TypeError):
            grad_accum_text(4, 8.0)
        with self.assertRaises(TypeError):
            grad_accum_text("4", 8)


if __name__ == "__main__":
    unittest.main()
