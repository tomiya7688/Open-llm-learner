# potting_soil_liters（U5502）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"鉢植えの用土の量を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from potting_soil_liters import potting_soil_liters


class PottingSoilLitersTest(unittest.TestCase):
    # {"責務":{"PottingSoilLitersTest":"potting_soil_liters の計算結果と拒否する入力を試験する"}}

    # 試験名: 円周率 × (直径 ÷ 2)² × 高さ ÷ 1000 を代表的な値で確かめる
    def test_typical_values(self):
        # 直径 20 cm、高さ 20 cm は 2π リットル。小数第二位で 6.28
        self.assertEqual(potting_soil_liters(20, 20), 6.28)
        # 直径 10 cm、高さ 10 cm は 0.785... リットル。小数第二位で 0.79
        self.assertEqual(potting_soil_liters(10, 10), 0.79)

    # 試験名: 小数第二位に四捨五入する（小数第三位以下は見ない）
    def test_round_to_two_decimals(self):
        # 直径 5 cm、高さ 5 cm は 0.0981... リットル。小数第二位で 0.10
        self.assertEqual(potting_soil_liters(5, 5), 0.1)
        # 直径 60 cm、高さ 60 cm は 169.646 リットル。小数第二位で 169.65
        self.assertEqual(potting_soil_liters(60, 60), 169.65)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            potting_soil_liters(-5, 20)
        with self.assertRaises(ValueError):
            potting_soil_liters(4.9, 20)
        with self.assertRaises(ValueError):
            potting_soil_liters(20, 61)
        with self.assertRaises(ValueError):
            potting_soil_liters(20, -1)

    # 試験名: 数値でない・有限でない入力は ValueError
    def test_rejects_non_numeric_and_non_finite(self):
        with self.assertRaises(ValueError):
            potting_soil_liters(False, 20)
        with self.assertRaises(ValueError):
            potting_soil_liters("20", 20)
        with self.assertRaises(ValueError):
            potting_soil_liters(20, float("nan"))

    # 試験名: 結果は小数第二位までの float で、単位はリットル
    def test_result_type_and_display(self):
        result = potting_soil_liters(20, 20)
        self.assertIsInstance(result, float)
        # 表示は 6.28 の形（小数第二位まで）
        self.assertEqual(repr(result), "6.28")
        self.assertEqual(round(result, 2), result)


if __name__ == "__main__":
    unittest.main()
