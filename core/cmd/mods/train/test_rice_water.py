# rice_water（U4508）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"米の水加減の計算、既定の倍率、不正な入力の拒否を試験する"}}
import unittest

from rice_water import rice_water_ml


class RiceWaterMlTest(unittest.TestCase):
    # {"責務":{"RiceWaterMlTest":"rice_water_ml の水の量と拒否する入力を試験する"}}

    # 試験名: 一合は 180ml として倍率を掛ける
    def test_one_go_is_180ml_times_ratio(self):
        # 既定の倍率 1.2 で一合は 216ml
        self.assertEqual(rice_water_ml(1), 216.0)
        # 倍率を 1.0 にすると 180ml
        self.assertEqual(rice_water_ml(1, 1.0), 180.0)

    # 合数に比例して水の量が増える
    def test_amount_scales_with_go(self):
        self.assertEqual(rice_water_ml(2, 1.0), 360.0)
        self.assertEqual(rice_water_ml(0.5, 1.0), 90.0)

    # 0 以下の合数や倍率は拒否する
    def test_rejects_non_positive_values(self):
        with self.assertRaises(ValueError):
            rice_water_ml(0)
        with self.assertRaises(ValueError):
            rice_water_ml(1, 0)
        with self.assertRaises(ValueError):
            rice_water_ml(-1)

    # 数値でない値や bool は拒否する
    def test_rejects_non_numeric_input(self):
        with self.assertRaises(ValueError):
            rice_water_ml("1")
        with self.assertRaises(ValueError):
            rice_water_ml(True)


if __name__ == "__main__":
    unittest.main()
