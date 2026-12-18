import unittest

from neo_batch_size_fit_check import batch_size_fit_check


# 試験: バッチ幅と空きメモリの検査を確かめる
class TestBatchSizeFitCheck(unittest.TestCase):
    # 正常系: 必要量（幅 × 0.5 GB）が空きメモリ以下なら ok
    def test_fits(self):
        self.assertEqual(batch_size_fit_check(4, 8.0), {"ok": True, "problems": []})

    # 境界: 必要量がちょうど空きメモリに等しければ ok、超えると問題
    def test_boundary(self):
        self.assertEqual(batch_size_fit_check(1, 0.5), {"ok": True, "problems": []})
        self.assertEqual(batch_size_fit_check(2, 0.5), {"ok": False, "problems": ["バッチが大きすぎる"]})

    # 範囲外: 幅が 1 未満、空きメモリが負または無限大なら ValueError
    def test_out_of_range(self):
        with self.assertRaises(ValueError):
            batch_size_fit_check(0, 8.0)
        with self.assertRaises(ValueError):
            batch_size_fit_check(1, -1.0)
        with self.assertRaises(ValueError):
            batch_size_fit_check(1, float("inf"))

    # 型エラー: 幅が int でない、空きメモリが数値でない（bool を含む）なら TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            batch_size_fit_check(True, 8.0)
        with self.assertRaises(TypeError):
            batch_size_fit_check(2.0, 8.0)
        with self.assertRaises(TypeError):
            batch_size_fit_check(2, "8")
        with self.assertRaises(TypeError):
            batch_size_fit_check(2, True)


if __name__ == "__main__":
    unittest.main()
