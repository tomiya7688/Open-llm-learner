# plum_liquor_sugar（U5303）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"梅酒の氷砂糖の式、瓶に入らない梅の拒否、結果の型と表示を試験する"}}
import unittest

from plum_liquor_sugar import plum_liquor_sugar


class PlumLiquorSugarTest(unittest.TestCase):
    # {"責務":{"PlumLiquorSugarTest":"plum_liquor_sugar の代表値、拒否する入力、結果の型を試験する"}}

    # 試験名: 梅の重さの半分を氷砂糖にする式を代表値で確かめる
    def test_typical_values(self):
        # 梅 600 グラムと 1 リットルの瓶なら、氷砂糖は 300 グラム
        self.assertEqual(plum_liquor_sugar(600, 1.0), 300)
        # 梅 1000 グラムと 2 リットルの瓶なら、氷砂糖は 500 グラム
        self.assertEqual(plum_liquor_sugar(1000, 2), 500)
        # 梅が 0 グラムなら、氷砂糖も 0 グラム
        self.assertEqual(plum_liquor_sugar(0, 1), 0)

    # 試験名: 0.5 グラムの端数は四捨五入（切り上げ）される
    def test_half_gram_rounds_up(self):
        # 梅 301 グラムは氷砂糖 150.5 グラムになり、151 グラムに切り上げる
        self.assertEqual(plum_liquor_sugar(301, 1), 151)

    # 試験名: 瓶の容量の 0.6 倍（1 リットルで 600 グラム）を超える梅は ValueError
    def test_rejects_plum_that_does_not_fit(self):
        # 1 リットルの瓶には 600 グラムまでなので、601 グラムは入らない
        with self.assertRaises(ValueError):
            plum_liquor_sugar(601, 1)
        # 上限ちょうどの 1200 グラムは 2 リットルの瓶に入る（拒否しない）
        self.assertEqual(plum_liquor_sugar(1200, 2), 600)

    # 試験名: 負の値、瓶の容量が 0 以下、数値でない入力は ValueError
    def test_rejects_negative_and_invalid(self):
        with self.assertRaises(ValueError):
            plum_liquor_sugar(-1, 1)
        with self.assertRaises(ValueError):
            plum_liquor_sugar(100, 0)
        with self.assertRaises(ValueError):
            plum_liquor_sugar(100, -1)
        with self.assertRaises(ValueError):
            plum_liquor_sugar(100, float("nan"))
        with self.assertRaises(ValueError):
            plum_liquor_sugar(True, 1)

    # 試験名: 結果は整数のグラムで、表示の形は「300グラム」になる
    def test_result_is_int_grams(self):
        result = plum_liquor_sugar(600, 1.0)
        self.assertIsInstance(result, int)
        self.assertNotIsInstance(result, bool)
        self.assertEqual(f"{result}グラム", "300グラム")


if __name__ == "__main__":
    unittest.main()
