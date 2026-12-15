import copy
import unittest

import serving_scale


# 分量の人数換算（scale_ingredients）の試験
class TestScaleIngredients(unittest.TestCase):
    # 正常系: 新しい人数 ÷ 元の人数 を掛け、単位と名前は変えない
    def test_scales_amount_and_keeps_name_and_unit(self):
        items = [{"name": "米", "amount": 300, "unit": "g"}]
        result = serving_scale.scale_ingredients(items, 2, 4)
        self.assertEqual(result, [{"name": "米", "amount": 600.0, "unit": "g"}])

    # 小数第一位で四捨五入する（100 × 2/3 = 66.666… は 66.7）
    def test_rounds_to_one_decimal(self):
        result = serving_scale.scale_ingredients([{"name": "水", "amount": 100, "unit": "ml"}], 3, 2)
        self.assertEqual(result[0]["amount"], 66.7)

    # 境界: 0.25 は半分を切り上げて 0.3 になる（二進の誤差に左右されない）
    def test_half_rounds_up(self):
        result = serving_scale.scale_ingredients([{"name": "塩", "amount": 0.25, "unit": "g"}], 1, 1)
        self.assertEqual(result[0]["amount"], 0.3)

    # 境界: 分量 0 と、人数が同じ場合は変わらない
    def test_zero_amount_and_same_people(self):
        items = [{"name": "油", "amount": 0, "unit": "ml"}, {"name": "卵", "amount": 1.5, "unit": "個"}]
        result = serving_scale.scale_ingredients(items, 4, 4)
        self.assertEqual([r["amount"] for r in result], [0.0, 1.5])

    # 入力の辞書は書き換えず、空の材料の列は空の結果になる
    def test_does_not_mutate_input(self):
        items = [{"name": "米", "amount": 300, "unit": "g"}]
        original = copy.deepcopy(items)
        serving_scale.scale_ingredients(items, 1, 2)
        self.assertEqual(items, original)
        self.assertEqual(serving_scale.scale_ingredients([], 1, 2), [])

    # 拒否: 人数が 1 未満・整数でない・bool
    def test_rejects_invalid_people(self):
        items = [{"name": "米", "amount": 1, "unit": "g"}]
        with self.assertRaises(ValueError):
            serving_scale.scale_ingredients(items, 0, 2)
        with self.assertRaises(ValueError):
            serving_scale.scale_ingredients(items, 2, True)
        with self.assertRaises(ValueError):
            serving_scale.scale_ingredients(items, 2.0, 3)

    # 拒否: 分量が負・NaN・無限大・bool・数でない
    def test_rejects_invalid_amount(self):
        for bad in (-1, float("nan"), float("inf"), True, "1"):
            with self.subTest(amount=bad):
                with self.assertRaises(ValueError):
                    serving_scale.scale_ingredients([{"name": "米", "amount": bad, "unit": "g"}], 1, 2)

    # 拒否: 単位が空（空白だけを含む）・材料が辞書でない・名前が文字列でない
    def test_rejects_invalid_unit_and_item(self):
        with self.assertRaises(ValueError):
            serving_scale.scale_ingredients([{"name": "米", "amount": 1, "unit": ""}], 1, 2)
        with self.assertRaises(ValueError):
            serving_scale.scale_ingredients([{"name": "米", "amount": 1, "unit": "  "}], 1, 2)
        with self.assertRaises(ValueError):
            serving_scale.scale_ingredients(["米"], 1, 2)
        with self.assertRaises(ValueError):
            serving_scale.scale_ingredients([{"name": 1, "amount": 1, "unit": "g"}], 1, 2)


if __name__ == "__main__":
    unittest.main()
