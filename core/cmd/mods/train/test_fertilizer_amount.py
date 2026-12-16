# fertilizer_amount（U4701）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"植物の種類と面積から肥料の量を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from fertilizer_amount import fertilizer_amount_grams


class FertilizerAmountGramsTest(unittest.TestCase):
    # {"責務":{"FertilizerAmountGramsTest":"fertilizer_amount_grams の計算結果と拒否する入力を試験する"}}

    # 面積に一平方メートル当たりの量を掛け、グラムで返す
    def test_multiplies_area_by_rate_and_returns_grams(self):
        # 野菜は 10 g/m2 なので、5 m2 で 50 g
        self.assertEqual(fertilizer_amount_grams("野菜", 5), 50)
        # 果樹は 15 g/m2 なので、2 m2 で 30 g
        self.assertEqual(fertilizer_amount_grams("果樹", 2), 30)
        # 芝は 5 g/m2 なので、10 m2 で 50 g
        self.assertEqual(fertilizer_amount_grams("芝", 10), 50)

    # 小数の面積は整数グラムに四捨五入する
    def test_rounds_fraction_to_integer_grams(self):
        # 花は 8 g/m2、1.1 m2 で 8.8 g を 9 g に丸める
        self.assertEqual(fertilizer_amount_grams("花", 1.1), 9)

    # 表に無い植物の種類は ValueError にする
    def test_rejects_unknown_plant(self):
        with self.assertRaises(ValueError):
            fertilizer_amount_grams("樹木", 5)
        with self.assertRaises(ValueError):
            fertilizer_amount_grams(None, 5)

    # 面積が 0 以下、数値でない、有限でない時は ValueError にする
    def test_rejects_invalid_area(self):
        with self.assertRaises(ValueError):
            fertilizer_amount_grams("野菜", 0)
        with self.assertRaises(ValueError):
            fertilizer_amount_grams("野菜", -1)
        with self.assertRaises(ValueError):
            fertilizer_amount_grams("野菜", True)
        with self.assertRaises(ValueError):
            fertilizer_amount_grams("野菜", float("inf"))


if __name__ == "__main__":
    unittest.main()
