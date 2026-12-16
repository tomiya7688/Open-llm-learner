# mochi_water_ratio（U4818）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"餅米の水の量の計算、丸め、拒否する入力を試験する"}}
import unittest

from mochi_water_ratio import mochi_water_ratio


class MochiWaterRatioTest(unittest.TestCase):
    # {"責務":{"MochiWaterRatioTest":"mochi_water_ratio の計算結果と拒否する入力を試験する"}}

    # 試験名: 重さに割合を掛けて水の量を求める
    def test_multiplies_weight_by_ratio(self):
        # 3 キログラムに割合 0.5 を掛けると 1.5 リットル
        self.assertEqual(mochi_water_ratio(3, 0.5), 1.5)

    # 試験名: 小数第一位に丸める
    def test_rounds_to_one_decimal(self):
        # 1.24 キログラム × 1 は 1.2 リットル（小数第二位で切り捨て）
        self.assertEqual(mochi_water_ratio(1.24, 1), 1.2)

    # 試験名: 重さが 0 なら 0.0 を返す
    def test_zero_weight_returns_zero(self):
        self.assertEqual(mochi_water_ratio(0, 1), 0.0)

    # 試験名: 割合が 0〜2 の外は拒否し、境界の値は通す
    def test_ratio_range_is_zero_to_two(self):
        self.assertEqual(mochi_water_ratio(1, 0), 0.0)
        self.assertEqual(mochi_water_ratio(1, 2), 2.0)
        with self.assertRaises(ValueError):
            mochi_water_ratio(1, -0.1)
        with self.assertRaises(ValueError):
            mochi_water_ratio(1, 2.1)

    # 試験名: 負の重さや数値でない入力は拒否する
    def test_rejects_invalid_weight(self):
        with self.assertRaises(ValueError):
            mochi_water_ratio(-1, 1)
        with self.assertRaises(ValueError):
            mochi_water_ratio(None, 1)
