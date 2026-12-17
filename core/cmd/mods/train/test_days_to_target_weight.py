# days_to_target_weight（U5411）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"日数の切り上げ、範囲外の拒否、表示文を試験する"}}
import unittest

from days_to_target_weight import days_to_target_weight, days_to_target_weight_display


class DaysToTargetWeightTest(unittest.TestCase):
    # {"責務":{"DaysToTargetWeightTest":"日数の計算と拒否する入力、表示文を試験する"}}

    # 試験名: 代表的な値で切り上げた日数になる
    def test_representative_values_round_up(self):
        # 差 2.0 kg、週 0.5 kg → 2.0 ÷ (0.5/7) = 28 日ちょうど
        self.assertEqual(days_to_target_weight(70.0, 68.0, 0.5), 28)
        # 差 1.0 kg、週 0.3 kg → 1.0 ÷ (0.3/7) = 23.33… → 24 日
        self.assertEqual(days_to_target_weight(60.0, 59.0, 0.3), 24)

    # 試験名: 今の体重が目標以下なら 0 日
    def test_zero_when_already_at_or_below_target(self):
        self.assertEqual(days_to_target_weight(60.0, 60.0, 0.5), 0)
        self.assertEqual(days_to_target_weight(55.0, 60.0, 0.5), 0)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_out_of_range_and_negative(self):
        with self.assertRaises(ValueError):
            days_to_target_weight(-60.0, 50.0, 0.5)
        with self.assertRaises(ValueError):
            days_to_target_weight(19.9, 18.0, 0.5)
        with self.assertRaises(ValueError):
            days_to_target_weight(60.0, 50.0, 0.04)
        with self.assertRaises(ValueError):
            days_to_target_weight(60.0, 50.0, 1.5)
        with self.assertRaises(ValueError):
            days_to_target_weight(60.0, 50.0, True)

    # 試験名: 結果は整数の日数で、表示文は単位「日」を付ける
    def test_result_is_int_days_and_display(self):
        days = days_to_target_weight(70.0, 68.0, 0.5)
        self.assertIsInstance(days, int)
        self.assertEqual(days_to_target_weight_display(days), "28 日")
        self.assertEqual(days_to_target_weight_display(0), "0 日")

    # 試験名: 表示文は負の値や整数でない値を拒否する
    def test_display_rejects_bad_days(self):
        with self.assertRaises(ValueError):
            days_to_target_weight_display(-1)
        with self.assertRaises(ValueError):
            days_to_target_weight_display(1.5)


if __name__ == "__main__":
    unittest.main()
