#!/usr/bin/env python3
# 猫の餌の日割りの試験: 年齢の区分ごとの係数と回数・四捨五入・単位と表示・不正な入力の拒否を確かめる。
# {"責務":{"TestCatFoodDaily":"cat_food_daily が体重と年齢の区分から一日の量と一回分の量（グラム）を返し、不正な入力を拒否することを確かめる"},"処理":["年齢の区分ごとの計算を確かめる","四捨五入の向きを確かめる","単位と表示の形を確かめる","不正な入力で ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cat_food_daily  # noqa: E402


class TestCatFoodDaily(unittest.TestCase):
    # {"責務":{"TestCatFoodDaily":"猫の餌の日割りの試験をまとめる"},"処理":["正常系と異常系の試験を実行する"],"引数":[],"戻り値":[],"副作用":{}}

    def test_daily_amount_depends_on_age_group(self):
        # 子猫 2.0 kg は 50 g/kg で一日 100 g、4 回なので一回 25 g
        result = cat_food_daily.cat_food_daily(2.0, "kitten")
        self.assertEqual(result["daily_grams"], 100)
        self.assertEqual(result["meal_count"], 4)
        self.assertEqual(result["per_meal_grams"], 25)
        # 成猫 4.0 kg は 40 g/kg で一日 160 g、2 回なので一回 80 g
        result = cat_food_daily.cat_food_daily(4.0, "adult")
        self.assertEqual(result["daily_grams"], 160)
        self.assertEqual(result["per_meal_grams"], 80)

    def test_rounds_half_up(self):
        # 老猫 3.0 kg は 35 g/kg で一日 105 g、2 回で割ると 52.5 g を四捨五入して 53 g
        result = cat_food_daily.cat_food_daily(3.0, "senior")
        self.assertEqual(result["daily_grams"], 105)
        self.assertEqual(result["per_meal_grams"], 53)

    def test_unit_and_display_form(self):
        # 量はグラムの整数で、表示は決まった形になる
        result = cat_food_daily.cat_food_daily(4.0, "adult")
        self.assertIsInstance(result["daily_grams"], int)
        self.assertIsInstance(result["per_meal_grams"], int)
        self.assertEqual(result["display"], "一日 160 グラム・2 回（一回 80 グラム）")

    def test_invalid_input_raises_value_error(self):
        # 未知の年齢の区分、範囲外の体重、真偽値や文字列の体重は拒否する
        cases = [
            (2.0, "baby"),
            (0.4, "adult"),
            (20.5, "adult"),
            (True, "adult"),
            ("4.0", "adult"),
        ]
        for weight, age_group in cases:
            with self.subTest(weight=weight, age_group=age_group):
                with self.assertRaises(ValueError):
                    cat_food_daily.cat_food_daily(weight, age_group)


if __name__ == "__main__":
    unittest.main()
