# sushi_rice_water（U5202）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"寿司飯の水の量の計算と、範囲外・未知の種類の拒否を試験する"}}
import unittest

from sushi_rice_water import sushi_rice_water


class SushiRiceWaterTest(unittest.TestCase):
    # {"責務":{"SushiRiceWaterTest":"sushi_rice_water の計算結果と拒否する入力を試験する"}}

    # 試験名: 米の重さに種類ごとの割合を掛けてミリリットルにする
    def test_multiplies_ratio_by_kind(self):
        # 新米 1.1、普通 1.2、古米 1.3 の割合で求める
        self.assertEqual(sushi_rice_water(1000, "新米"), 1100)
        self.assertEqual(sushi_rice_water(1000, "普通"), 1200)
        self.assertEqual(sushi_rice_water(1000, "古米"), 1300)

    # 試験名: 0.5 は切り上げて整数のミリリットルにする
    def test_rounds_half_up_to_integer(self):
        # 新米 5 グラムは 5.5 ミリリットルを 6 にする
        self.assertEqual(sushi_rice_water(5, "新米"), 6)
        # 普通 2.5 グラムは 3.0 ミリリットル
        self.assertEqual(sushi_rice_water(2.5, "普通"), 3)

    # 試験名: 未知の種類や範囲外の重さは ValueError で拒否する
    def test_rejects_unknown_kind_or_out_of_range(self):
        with self.assertRaises(ValueError):
            sushi_rice_water(1000, "特別")
        with self.assertRaises(ValueError):
            sushi_rice_water(1000, "")
        with self.assertRaises(ValueError):
            sushi_rice_water(-1, "普通")
        with self.assertRaises(ValueError):
            sushi_rice_water(0, "普通")
        with self.assertRaises(ValueError):
            sushi_rice_water(5001, "普通")
        with self.assertRaises(ValueError):
            sushi_rice_water(False, "普通")
        with self.assertRaises(ValueError):
            sushi_rice_water(float("inf"), "普通")

    # 試験名: 結果は整数のミリリットルで返す
    def test_result_is_integer_ml(self):
        result = sushi_rice_water(300, "古米")
        # 単位はミリリットルの整数
        self.assertIsInstance(result, int)
        self.assertEqual(result, 390)


if __name__ == "__main__":
    unittest.main()
