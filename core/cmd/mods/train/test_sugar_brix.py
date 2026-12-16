# sugar_brix（U4524）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"砂糖の量の計算と、不正な入力の拒否を試験する"}}
import unittest

from sugar_brix import sugar_grams


class SugarGramsTest(unittest.TestCase):
    # {"責務":{"SugarGramsTest":"sugar_grams の計算結果と拒否する入力を試験する"}}

    # 試験名: 重さに目標と現在の差を掛ける
    def test_multiplies_weight_by_difference(self):
        # 1000 g の果物で糖度を 10% から 20% にするには、(20 − 10) を百で割った割合を重さに掛ける
        self.assertAlmostEqual(sugar_grams(1000, 10, 20), 100.0)

    # 目標と現在が同じなら砂糖は 0 g
    def test_same_brix_needs_no_sugar(self):
        self.assertEqual(sugar_grams(500, 12, 12), 0.0)

    # 目標が現在より低い時は拒否する
    def test_target_lower_than_current_is_rejected(self):
        with self.assertRaises(ValueError):
            sugar_grams(1000, 20, 10)

    # 糖度が 0 から 100 の範囲外なら拒否する
    def test_brix_out_of_range_is_rejected(self):
        with self.assertRaises(ValueError):
            sugar_grams(1000, -1, 10)
        with self.assertRaises(ValueError):
            sugar_grams(1000, 10, 101)


if __name__ == "__main__":
    unittest.main()
