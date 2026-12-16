# baby_food_portion（U5008）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"離乳食の一回の量と一日の回数を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from baby_food_portion import baby_food_portion


class BabyFoodPortionTest(unittest.TestCase):
    # {"責務":{"BabyFoodPortionTest":"baby_food_portion の計算結果、単位と表示の形、拒否する入力を試験する"}}

    # 試験名: 一回の量は体重に区分の係数を掛けて求める
    def test_portion_formula(self):
        # 6 か月（係数 2.0）、体重 7 kg は 14.0 g・1 回
        self.assertEqual(baby_food_portion(6, 7), {"一回の量": 14.0, "一日の回数": 1})
        # 8 か月（係数 4.0）、体重 8 kg は 32.0 g・2 回
        self.assertEqual(baby_food_portion(8, 8), {"一回の量": 32.0, "一日の回数": 2})

    # 試験名: 回数は月齢の区分から取る（区分の境界で回数が変わる）
    def test_meal_count_by_band(self):
        self.assertEqual(baby_food_portion(5, 7)["一日の回数"], 1)
        self.assertEqual(baby_food_portion(7, 7)["一日の回数"], 2)
        self.assertEqual(baby_food_portion(9, 7)["一日の回数"], 3)
        self.assertEqual(baby_food_portion(18, 7)["一日の回数"], 3)

    # 試験名: 結果の単位（グラム）と表示の形（一回の量・一日の回数のキー、小数第一位）を確かめる
    def test_output_shape_and_unit(self):
        result = baby_food_portion(10, 8.25)
        self.assertEqual(set(result.keys()), {"一回の量", "一日の回数"})
        # 8.25 kg × 6.0 g/kg = 49.5 g
        self.assertEqual(result["一回の量"], 49.5)

    # 試験名: 月齢が範囲外や整数でない時は ValueError にする
    def test_rejects_bad_age(self):
        with self.assertRaises(ValueError):
            baby_food_portion(4, 7)
        with self.assertRaises(ValueError):
            baby_food_portion(19, 7)
        with self.assertRaises(ValueError):
            baby_food_portion(6.5, 7)

    # 試験名: 体重が範囲外や数値でない時は ValueError にする
    def test_rejects_bad_weight(self):
        with self.assertRaises(ValueError):
            baby_food_portion(6, 0)
        with self.assertRaises(ValueError):
            baby_food_portion(6, 31)
        with self.assertRaises(ValueError):
            baby_food_portion(6, "7")


if __name__ == "__main__":
    unittest.main()
