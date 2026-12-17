# fish_salt_grams（U5501）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"切り身の塩振りの量を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from fish_salt_grams import fish_salt_grams


class FishSaltGramsTest(unittest.TestCase):
    # {"責務":{"FishSaltGramsTest":"fish_salt_grams の計算結果と拒否する入力を試験する"}}

    # 試験名: 重さ × 割合 ÷ 100 を代表的な値で確かめる
    def test_typical_values(self):
        # 1000 g の 1.5% は 15 g
        self.assertEqual(fish_salt_grams(1000, 1.5), 15.0)
        # 2000 g の 2.0% は 40 g
        self.assertEqual(fish_salt_grams(2000, 2.0), 40.0)
        # 500 g の 0.5% は 2.5 g
        self.assertEqual(fish_salt_grams(500, 0.5), 2.5)

    # 試験名: 小数第一位に half-up で四捨五入する
    def test_round_half_up_to_one_decimal(self):
        # 50 g の 0.5% は 0.25 g。half-up なので 0.3 になる
        self.assertEqual(fish_salt_grams(50, 0.5), 0.3)
        # 1234 g の 1.3% は 16.042 g。小数第一位にすると 16.0 になる
        self.assertEqual(fish_salt_grams(1234, 1.3), 16.0)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        # 負の重さ、範囲外の重さ、範囲外の割合を拒否する
        with self.assertRaises(ValueError):
            fish_salt_grams(-1, 1.5)
        with self.assertRaises(ValueError):
            fish_salt_grams(49.9, 1.5)
        with self.assertRaises(ValueError):
            fish_salt_grams(5001, 1.5)
        with self.assertRaises(ValueError):
            fish_salt_grams(1000, 0.4)
        with self.assertRaises(ValueError):
            fish_salt_grams(1000, 3.1)
        with self.assertRaises(ValueError):
            fish_salt_grams(1000, -1.0)

    # 試験名: 数値でない・有限でない入力は ValueError
    def test_rejects_non_numeric_and_non_finite(self):
        with self.assertRaises(ValueError):
            fish_salt_grams(True, 1.5)
        with self.assertRaises(ValueError):
            fish_salt_grams("1000", 1.5)
        with self.assertRaises(ValueError):
            fish_salt_grams(float("nan"), 1.5)
        with self.assertRaises(ValueError):
            fish_salt_grams(1000, float("inf"))

    # 試験名: 結果は小数第一位までの float で、単位はグラム
    def test_result_type_and_display(self):
        result = fish_salt_grams(1000, 1.5)
        # 戻り値は float で、表示は 15.0 の形になる
        self.assertIsInstance(result, float)
        self.assertEqual(repr(result), "15.0")
        # 小数第一位までしか持たない
        self.assertEqual(round(fish_salt_grams(1234, 1.3), 1), fish_salt_grams(1234, 1.3))


if __name__ == "__main__":
    unittest.main()
