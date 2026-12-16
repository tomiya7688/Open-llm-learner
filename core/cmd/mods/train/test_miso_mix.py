# miso_mix（U4704）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"大豆の重さと麹・塩の割合から麹と塩の量を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from miso_mix import miso_mix_amounts


class MisoMixAmountsTest(unittest.TestCase):
    # {"責務":{"MisoMixAmountsTest":"miso_mix_amounts の計算結果と拒否する入力を試験する"}}

    # 大豆の重さに麹と塩の割合を掛け、二つの量を分けて返す
    def test_multiplies_soybean_by_koji_and_salt_separately(self):
        # 1000 g の大豆に麹 100% で 1000.0 g、既定の塩 40% で 400.0 g
        self.assertEqual(miso_mix_amounts(1000, 100), {"麹": 1000.0, "塩": 400.0})

    # 塩の割合を引数で指定すると、その割合で塩の量を求める
    def test_uses_given_salt_percent(self):
        # 500 g の大豆に麹 50%、塩 10% なら麹 250.0 g、塩 50.0 g
        self.assertEqual(miso_mix_amounts(500, 50, 10), {"麹": 250.0, "塩": 50.0})

    # 結果は小数第一位に四捨五入する
    def test_rounds_results_to_one_decimal(self):
        # 333 g の大豆に麹 1%（3.33 g → 3.3 g）、塩 1%（3.33 g → 3.3 g）
        self.assertEqual(miso_mix_amounts(333, 1, 1), {"麹": 3.3, "塩": 3.3})

    # 麹の割合が 0 以下または 200 を超える時は ValueError にする
    def test_rejects_koji_percent_out_of_range(self):
        with self.assertRaises(ValueError):
            miso_mix_amounts(1000, 0)
        with self.assertRaises(ValueError):
            miso_mix_amounts(1000, 201)

    # 塩の割合が 0 以下または 60 を超える時は ValueError にする
    def test_rejects_salt_percent_out_of_range(self):
        with self.assertRaises(ValueError):
            miso_mix_amounts(1000, 100, 0)
        with self.assertRaises(ValueError):
            miso_mix_amounts(1000, 100, 61)

    # 大豆の重さが 0 以下、数値でない時は ValueError にする
    def test_rejects_invalid_soybean_weight(self):
        with self.assertRaises(ValueError):
            miso_mix_amounts(0, 100)
        with self.assertRaises(ValueError):
            miso_mix_amounts("1000", 100)


if __name__ == "__main__":
    unittest.main()
