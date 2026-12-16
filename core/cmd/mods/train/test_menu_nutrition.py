#!/usr/bin/env python3
# 献立の栄養の目安の試験: エネルギーの計算、表にない食品の警告、不正な入力の拒否を確かめる。
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import menu_nutrition  # noqa: E402

TABLE = {"ご飯": 168, "鶏肉": 200}


class MenuNutritionTest(unittest.TestCase):
    # {"責務":{"MenuNutritionTest":"menu_energy の振る舞いを確かめる"},"処理":["量に比例したエネルギーを確かめる","表にない食品の警告を確かめる","不正な入力が ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_energy_is_proportional_to_grams(self):
        # {"責務":{"test_energy_is_proportional_to_grams":"100g あたりの kcal を量に比例させて合計することを確かめる"},"処理":["ご飯 150g と鶏肉 100g を渡す","合計 kcal を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        energy, warnings = menu_nutrition.menu_energy([("ご飯", 150), ("鶏肉", 100)], TABLE)
        self.assertAlmostEqual(energy, 168 * 1.5 + 200)
        self.assertEqual(warnings, [])

    def test_unknown_food_returns_warning(self):
        # {"責務":{"test_unknown_food_returns_warning":"表にない食品は計算から外し、警告として返すことを確かめる"},"処理":["表にない食品を含む献立を渡す","kcal に含まれないことと警告の内容を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        energy, warnings = menu_nutrition.menu_energy([("ご飯", 100), ("謎の食品", 50)], TABLE)
        self.assertAlmostEqual(energy, 168.0)
        self.assertEqual(len(warnings), 1)
        self.assertIn("謎の食品", warnings[0])

    def test_empty_menu_returns_zero(self):
        # {"責務":{"test_empty_menu_returns_zero":"食材が無いときは 0 と警告なしを返すことを確かめる"},"処理":["空の献立を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(menu_nutrition.menu_energy([], TABLE), (0.0, []))

    def test_invalid_inputs_raise_value_error(self):
        # {"責務":{"test_invalid_inputs_raise_value_error":"不正な量・食品名・表の値が ValueError になることを確かめる"},"処理":["負の量・NaN・bool の量を拒否する","空の食品名を拒否する","負の kcal の表を拒否する","表が辞書でない場合を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        bad_cases = [
            ([("ご飯", -1)], TABLE),
            ([("ご飯", float("nan"))], TABLE),
            ([("ご飯", True)], TABLE),
            ([("", 10)], TABLE),
            ([("ご飯", 10)], {"ご飯": -5}),
            ([("ご飯", 10)], [("ご飯", 168)]),
        ]
        for items, table in bad_cases:
            with self.subTest(items=items, table=table):
                with self.assertRaises(ValueError):
                    menu_nutrition.menu_energy(items, table)


if __name__ == "__main__":
    unittest.main()
