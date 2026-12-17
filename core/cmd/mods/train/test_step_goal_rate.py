# step_goal_rate（U5506）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"歩数の達成率の計算、四捨五入、拒否する入力、結果の型と表示を試験する"}}
import unittest

from step_goal_rate import step_goal_rate


class StepGoalRateTest(unittest.TestCase):
    # {"責務":{"StepGoalRateTest":"step_goal_rate の計算結果、拒否する入力、結果の型と表示を試験する"}}

    # 試験名: 達成率 = 歩数 ÷ 目標 × 100 を小数第一位に四捨五入する
    def test_rate_is_rounded_to_one_decimal(self):
        # 8000 ÷ 10000 × 100 = 80.0
        self.assertEqual(step_goal_rate(8000, 10000), 80.0)
        # 3333 ÷ 10000 × 100 = 33.33 → 33.3
        self.assertEqual(step_goal_rate(3333, 10000), 33.3)
        # 1000 ÷ 3000 × 100 = 33.33… → 33.3
        self.assertEqual(step_goal_rate(1000, 3000), 33.3)
        # 12345 ÷ 10000 × 100 = 123.45 → 半分は切り上げて 123.5
        self.assertEqual(step_goal_rate(12345, 10000), 123.5)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            step_goal_rate(-1, 10000)
        with self.assertRaises(ValueError):
            step_goal_rate(100001, 10000)
        with self.assertRaises(ValueError):
            step_goal_rate(8000, 999)
        with self.assertRaises(ValueError):
            step_goal_rate(8000, 50001)

    # 試験名: 整数でない入力は ValueError（真偽値も拒否する）
    def test_rejects_non_integer(self):
        with self.assertRaises(ValueError):
            step_goal_rate("8000", 10000)
        with self.assertRaises(ValueError):
            step_goal_rate(8000.0, 10000)
        with self.assertRaises(ValueError):
            step_goal_rate(True, 10000)

    # 試験名: 結果は % の単位の float で、表示は小数第一位
    def test_result_type_and_display(self):
        rate = step_goal_rate(12345, 10000)
        self.assertIsInstance(rate, float)
        # 表示は「XX.X%」の形になる
        self.assertEqual(f"{rate:.1f}%", "123.5%")


if __name__ == "__main__":
    unittest.main()
