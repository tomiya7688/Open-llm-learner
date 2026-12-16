# calorie_burn（U4620）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"消費カロリーの目安の計算と、拒否する入力を試験する"}}
import unittest

from calorie_burn import calorie_burn_kcal

# 試験用の係数の表（kcal/(kg・分)）。実際の値は呼び出し側が決める。
TABLE = {"ウォーキング": 0.1, "ジョギング": 0.15}


class CalorieBurnKcalTest(unittest.TestCase):
    # {"責務":{"CalorieBurnKcalTest":"calorie_burn_kcal の計算結果と拒否する入力を試験する"}}

    # 試験名: 運動の係数に体重と時間を掛けて返す
    def test_coefficient_times_weight_and_minutes(self):
        self.assertEqual(calorie_burn_kcal("ウォーキング", 30, 60, TABLE), 180.0)
        self.assertEqual(calorie_burn_kcal("ジョギング", 20, 50, TABLE), 150.0)

    # 時間が 0 の時は 0 を返す
    def test_zero_minutes_gives_zero(self):
        self.assertEqual(calorie_burn_kcal("ウォーキング", 0, 60, TABLE), 0.0)

    # 表に無い種類は推測せず拒否する
    def test_rejects_exercise_not_in_table(self):
        with self.assertRaises(ValueError):
            calorie_burn_kcal("水泳", 30, 60, TABLE)
        with self.assertRaises(ValueError):
            calorie_burn_kcal(None, 30, 60, TABLE)

    # 係数の表が辞書でない時は拒否する
    def test_rejects_table_not_dict(self):
        with self.assertRaises(ValueError):
            calorie_burn_kcal("ウォーキング", 30, 60, [0.1])

    # 体重が 0 以下、時間が負の時は拒否する
    def test_rejects_non_positive_weight_or_negative_minutes(self):
        with self.assertRaises(ValueError):
            calorie_burn_kcal("ウォーキング", 30, 0, TABLE)
        with self.assertRaises(ValueError):
            calorie_burn_kcal("ウォーキング", -1, 60, TABLE)

    # 数値でない値、真偽値は拒否する
    def test_rejects_non_number(self):
        with self.assertRaises(ValueError):
            calorie_burn_kcal("ウォーキング", "30", 60, TABLE)
        with self.assertRaises(ValueError):
            calorie_burn_kcal("ウォーキング", 30, True, TABLE)


if __name__ == "__main__":
    unittest.main()
