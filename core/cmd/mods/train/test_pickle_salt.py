# pickle_salt（U4703）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"材料の重さと塩の割合から塩の量を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from pickle_salt import pickle_salt_grams


class PickleSaltGramsTest(unittest.TestCase):
    # {"責務":{"PickleSaltGramsTest":"pickle_salt_grams の計算結果と拒否する入力を試験する"}}

    # 材料の重さに塩の割合を掛け、グラムで返す
    def test_multiplies_weight_by_salt_percent(self):
        # 1000 g に 5% なら 50.0 g
        self.assertEqual(pickle_salt_grams(1000, 5), 50.0)
        # 800 g に 2.5% なら 20.0 g
        self.assertEqual(pickle_salt_grams(800, 2.5), 20.0)

    # 結果は小数第一位に四捨五入する
    def test_rounds_result_to_one_decimal(self):
        # 333 g に 1% なら 3.33 g を 3.3 g に丸める
        self.assertEqual(pickle_salt_grams(333, 1), 3.3)

    # 割合が範囲（1 以上 20 以下）の外なら ValueError にする
    def test_rejects_salt_percent_out_of_range(self):
        with self.assertRaises(ValueError):
            pickle_salt_grams(1000, 0.5)
        with self.assertRaises(ValueError):
            pickle_salt_grams(1000, 21)
        with self.assertRaises(ValueError):
            pickle_salt_grams(1000, -3)

    # 材料の重さが 0 以下、割合が数値でない時は ValueError にする
    def test_rejects_invalid_weight_or_type(self):
        with self.assertRaises(ValueError):
            pickle_salt_grams(0, 5)
        with self.assertRaises(ValueError):
            pickle_salt_grams(1000, "5")
        with self.assertRaises(ValueError):
            pickle_salt_grams(1000, True)


if __name__ == "__main__":
    unittest.main()
