# dye_bath_volume（U4816）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"染液の量の計算、丸め、拒否する入力を試験する"}}
import unittest

from dye_bath_volume import dye_bath_volume


class DyeBathVolumeTest(unittest.TestCase):
    # {"責務":{"DyeBathVolumeTest":"dye_bath_volume の計算結果と拒否する入力を試験する"}}

    # 試験名: 布の重さに浴比を掛けてリットルに直す
    def test_multiplies_weight_by_ratio_in_liters(self):
        # 500 グラムの布を浴比 20 で染めると 10000 ミリリットル、つまり 10.0 リットル
        self.assertEqual(dye_bath_volume(500, 20), 10.0)

    # 試験名: 小数第一位は四捨五入（0.5 は切り上げ）する
    def test_rounds_half_up_to_one_decimal(self):
        # 185 グラム × 10 = 1.85 リットルは、二進の誤差に頼らず 1.9 になる
        self.assertEqual(dye_bath_volume(185, 10), 1.9)

    # 試験名: 布の重さが 0 なら 0.0 を返す
    def test_zero_weight_returns_zero(self):
        self.assertEqual(dye_bath_volume(0, 20), 0.0)

    # 試験名: 浴比が 0 以下は拒否する
    def test_rejects_non_positive_ratio(self):
        with self.assertRaises(ValueError):
            dye_bath_volume(500, 0)
        with self.assertRaises(ValueError):
            dye_bath_volume(500, -1)

    # 試験名: 負の重さ・数値でない入力・bool は拒否する
    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            dye_bath_volume(-1, 20)
        with self.assertRaises(ValueError):
            dye_bath_volume("500", 20)
        with self.assertRaises(ValueError):
            dye_bath_volume(True, 20)
