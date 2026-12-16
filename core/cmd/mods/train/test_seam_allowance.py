# seam_allowance（U4521）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"縫い代を足す計算と、不正な入力の拒否を試験する"}}
import unittest

from seam_allowance import cut_size


class CutSizeTest(unittest.TestCase):
    # {"責務":{"CutSizeTest":"cut_size の計算結果と拒否する入力を試験する"}}

    # 試験名: 両側の縫い代を足す
    def test_adds_seam_on_both_sides(self):
        # 仕上がり 20 cm に片側 1.5 cm ずつなら、裁つ寸法は 23 cm
        self.assertAlmostEqual(cut_size(20, 1.5), 23.0)

    # 縫い代が 0 の時は仕上がりと同じ寸法になる
    def test_zero_seam_keeps_size(self):
        self.assertEqual(cut_size(30, 0), 30.0)

    # 負の縫い代は拒否する
    def test_negative_seam_is_rejected(self):
        with self.assertRaises(ValueError):
            cut_size(20, -1)

    # 数値でない値や bool は拒否する
    def test_non_number_is_rejected(self):
        with self.assertRaises(ValueError):
            cut_size("20", 1)
        with self.assertRaises(ValueError):
            cut_size(20, True)


if __name__ == "__main__":
    unittest.main()
