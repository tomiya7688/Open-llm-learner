# weight_goal_days（U4610）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"目標体重までの日数の計算と、範囲外の入力の拒否を試験する"}}
import unittest

from weight_goal_days import days_to_goal_weight


class DaysToGoalWeightTest(unittest.TestCase):
    # {"責務":{"DaysToGoalWeightTest":"days_to_goal_weight の計算結果と拒否する入力を試験する"}}

    # 試験名: 差を一か月の量で割って日数に直し、切り上げる
    def test_divides_difference_and_rounds_up(self):
        # 差 3 kg、一か月 1 kg 減 → 90 日ちょうど
        self.assertEqual(days_to_goal_weight(70, 67, 1), 90)
        # 差 2 kg、一か月 1.5 kg 減 → 2 × 30 / 1.5 = 40 日ちょうど
        self.assertEqual(days_to_goal_weight(70, 68, 1.5), 40)
        # 差 1 kg、一か月 4 kg 減 → 7.5 日 を切り上げて 8 日
        self.assertEqual(days_to_goal_weight(70, 69, 4), 8)

    # 現在と目標が同じ時は 0 日
    def test_same_weight_is_zero_days(self):
        self.assertEqual(days_to_goal_weight(70, 70, 1), 0)

    # 目標が現在より重い時と、減らす量が 0 以下の時は拒否する
    def test_rejects_heavier_target_or_non_positive_rate(self):
        with self.assertRaises(ValueError):
            days_to_goal_weight(70, 71, 1)
        with self.assertRaises(ValueError):
            days_to_goal_weight(70, 67, 0)
        with self.assertRaises(ValueError):
            days_to_goal_weight(70, 67, -1)


if __name__ == "__main__":
    unittest.main()
