# miso_salt_amount（U5302）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"味噌の塩の量の式、範囲外の拒否、結果の型と表示を試験する"}}
import unittest

from miso_salt_amount import miso_salt_amount


class MisoSaltAmountTest(unittest.TestCase):
    # {"責務":{"MisoSaltAmountTest":"miso_salt_amount の代表値、拒否する入力、結果の型を試験する"}}

    # 試験名: 大豆 0.12 と麹 0.06 の割合を代表値で確かめる
    def test_typical_values(self):
        # 大豆 1000 グラムは 120 グラム、麹 500 グラムは 30 グラム、合わせて 150 グラム
        self.assertEqual(miso_salt_amount(1000, 500), 150)
        self.assertEqual(miso_salt_amount(1000, 0), 120)
        self.assertEqual(miso_salt_amount(0, 0), 0)
        # 上限どうしでも 1800 グラム
        self.assertEqual(miso_salt_amount(10000, 10000), 1800)

    # 試験名: 0.5 グラム未満は切り捨て、0.5 グラム以上は切り上げ（四捨五入）
    def test_rounding_to_whole_grams(self):
        # 大豆 4 グラムは 0.48 で 0 グラム
        self.assertEqual(miso_salt_amount(4, 0), 0)
        # 大豆 5 グラムは 0.6 で 1 グラム
        self.assertEqual(miso_salt_amount(5, 0), 1)

    # 試験名: 負の値、範囲外、数値でない入力は ValueError
    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            miso_salt_amount(-1, 0)
        with self.assertRaises(ValueError):
            miso_salt_amount(0, -0.5)
        with self.assertRaises(ValueError):
            miso_salt_amount(10001, 0)
        with self.assertRaises(ValueError):
            miso_salt_amount(0, 10001)
        with self.assertRaises(ValueError):
            miso_salt_amount(True, 0)
        with self.assertRaises(ValueError):
            miso_salt_amount(float("nan"), 0)

    # 試験名: 結果は整数のグラムで、表示の形は「150グラム」になる
    def test_result_is_int_grams(self):
        result = miso_salt_amount(1000, 500)
        self.assertIsInstance(result, int)
        self.assertNotIsInstance(result, bool)
        self.assertEqual(f"{result}グラム", "150グラム")


if __name__ == "__main__":
    unittest.main()
