# pet_food_grams（U5323）の試験。代表的な値・範囲外の入力・表示の形を確かめる。
import unittest

from pet_food_grams import format_grams, pet_food_grams


class PetFoodGramsTest(unittest.TestCase):
    # 代表的な体重・区分・熱量で、式どおりの量になるかを確かめる
    def test_representative_values(self):
        # 10 キログラムの成犬、350 キロカロリー: 70 × 10^0.75 × 1.6 ÷ 350 × 100 ≒ 179.9 → 180
        self.assertEqual(pet_food_grams(10, "成犬", 350), 180)
        # 4 キログラムの子犬、400 キロカロリー: 70 × 4^0.75 × 2.0 ÷ 400 × 100 ≒ 98.99 → 99
        self.assertEqual(pet_food_grams(4, "子犬", 400), 99)
        # 最小の体重 0.5 キログラム、100 キロカロリーのシニア: 70 × 0.5^0.75 × 1.2 ≒ 49.95 → 50
        self.assertEqual(pet_food_grams(0.5, "シニア", 100), 50)

    # 体重・熱量の範囲外、区分の不明、型違いは ValueError
    def test_out_of_range_or_invalid_raises(self):
        for weight, age, kcal in [
            (0.4, "成犬", 350),
            (91, "成犬", 350),
            (10, "成犬", 99),
            (10, "成犬", 601),
            (10, "老犬", 350),
            (-1, "子犬", 300),
        ]:
            with self.subTest(weight=weight, age=age, kcal=kcal):
                with self.assertRaises(ValueError):
                    pet_food_grams(weight, age, kcal)
        for weight, age, kcal in [(None, "成犬", 350), (10, None, 350), (10, "成犬", "350")]:
            with self.subTest(weight=weight, age=age, kcal=kcal):
                with self.assertRaises(ValueError):
                    pet_food_grams(weight, age, kcal)

    # 結果は整数で、表示は「グラム」を付けた文字列になる
    def test_result_type_and_display(self):
        grams = pet_food_grams(10, "成犬", 350)
        self.assertIsInstance(grams, int)
        self.assertEqual(format_grams(grams), "180グラム")
        with self.assertRaises(ValueError):
            format_grams(180.0)


if __name__ == "__main__":
    unittest.main()
