# neo_size_fit の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"保存先の空きへの収まり判定、境界値、不正な入力の拒否を試験する"}}
import unittest

from neo_size_fit import fits_disk


class FitsDiskTest(unittest.TestCase):
    # {"責務":{"FitsDiskTest":"fits_disk の判定結果、境界値、拒否する入力を試験する"}}

    # 試験名: 余裕を掛けた空きの内側に収まれば True になる
    def test_fits_with_margin(self):
        # 400 ≤ 1000 × 0.5 = 500
        self.assertTrue(fits_disk(400, 1000, 0.5))

    # 試験名: 余裕を掛けた空きを超えると False になる
    def test_does_not_fit_when_over_margin(self):
        # 600 > 1000 × 0.5 = 500
        self.assertFalse(fits_disk(600, 1000, 0.5))

    # 試験名: ちょうど余裕を掛けた空きに等しい時は True になる（境界）
    def test_exact_boundary_fits(self):
        self.assertTrue(fits_disk(500, 1000, 0.5))

    # 試験名: 余裕の割合 1 なら空きをそのまま上限として判定する
    def test_margin_one_uses_full_free_space(self):
        self.assertTrue(fits_disk(1000, 1000, 1.0))
        self.assertFalse(fits_disk(1000.5, 1000, 1.0))

    # 試験名: 大きさが 0 なら、空きが 0 でも収まる
    def test_zero_size_fits_even_without_space(self):
        self.assertTrue(fits_disk(0, 0, 0.5))

    # 試験名: 余裕の割合が 0 や 1 を超えると ValueError になる
    def test_margin_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            fits_disk(1, 10, 0)
        with self.assertRaises(ValueError):
            fits_disk(1, 10, 1.5)

    # 試験名: 大きさや空きが負、または有限でないと ValueError になる
    def test_negative_or_non_finite_raises_value_error(self):
        with self.assertRaises(ValueError):
            fits_disk(-1, 10, 0.5)
        with self.assertRaises(ValueError):
            fits_disk(1, -10, 0.5)
        with self.assertRaises(ValueError):
            fits_disk(float("nan"), 10, 0.5)
        with self.assertRaises(ValueError):
            fits_disk(1, float("inf"), 0.5)

    # 試験名: bool や文字列は数値とみなさず TypeError になる
    def test_bool_and_str_raise_type_error(self):
        with self.assertRaises(TypeError):
            fits_disk(True, 10, 0.5)
        with self.assertRaises(TypeError):
            fits_disk(1, 10, "0.5")


if __name__ == "__main__":
    unittest.main()
