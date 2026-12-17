# neo_window_budget の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_window_budget import window_budget


# {"責務":{"WindowBudgetTest":"window_budget の合計と回数の計算、不正・空の入力を確かめる"},
#  "処理":["枠の minutes の合計と、端数を切り捨てた回数を確かめる","空の計画で 0 になることを確かめる","不正な秒数・型・minutes が例外になることを確かめる"]}
class WindowBudgetTest(unittest.TestCase):
    # 正常: minutes を合計し、steps は floor(合計 × 60 ÷ 秒数)
    def test_sums_minutes_and_counts_steps(self):
        plan = [{"minutes": 60}, {"minutes": 30}]
        self.assertEqual(window_budget(plan, step_seconds=60), {"total_minutes": 90, "steps": 90})

    # 正常: 端数は切り捨てる（90 分 × 60 ÷ 70 秒 = 77.14… → 77）
    def test_steps_are_floored(self):
        plan = [{"minutes": 90}]
        self.assertEqual(window_budget(plan, step_seconds=70), {"total_minutes": 90, "steps": 77})

    # 正常: 小数の秒数も受け付ける
    def test_float_step_seconds(self):
        plan = [{"minutes": 1}]
        self.assertEqual(window_budget(plan, step_seconds=0.5), {"total_minutes": 1, "steps": 120})

    # 正常: run_windows の戻り値をそのまま渡せる
    def test_accepts_run_windows_output_shape(self):
        plan = [{"start_min": 0, "end_min": 1439, "crosses_midnight": False, "minutes": 1440}]
        self.assertEqual(window_budget(plan, step_seconds=3600), {"total_minutes": 1440, "steps": 24})

    # 空: 計画が空なら、合計も回数も 0
    def test_empty_plan_gives_zero(self):
        self.assertEqual(window_budget([], step_seconds=60), {"total_minutes": 0, "steps": 0})

    # 不正: 秒数が 0 以下、inf、nan なら ValueError
    def test_invalid_step_seconds_raise_value_error(self):
        plan = [{"minutes": 10}]
        with self.assertRaises(ValueError):
            window_budget(plan, step_seconds=0)
        with self.assertRaises(ValueError):
            window_budget(plan, step_seconds=-5)
        with self.assertRaises(ValueError):
            window_budget(plan, step_seconds=float("inf"))
        with self.assertRaises(ValueError):
            window_budget(plan, step_seconds=float("nan"))

    # 不正: minutes が負、または minutes がない時は ValueError
    def test_bad_minutes_raise_value_error(self):
        with self.assertRaises(ValueError):
            window_budget([{"minutes": -1}], step_seconds=60)
        with self.assertRaises(ValueError):
            window_budget([{"start_min": 0}], step_seconds=60)

    # 不正: plan が配列でない、要素が辞書でない、minutes が整数でない、秒数が数でない時は TypeError
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            window_budget({"minutes": 10}, step_seconds=60)
        with self.assertRaises(TypeError):
            window_budget([10], step_seconds=60)
        with self.assertRaises(TypeError):
            window_budget([{"minutes": 1.5}], step_seconds=60)
        with self.assertRaises(TypeError):
            window_budget([{"minutes": 10}], step_seconds="60")
        with self.assertRaises(TypeError):
            window_budget([{"minutes": 10}], step_seconds=True)


if __name__ == "__main__":
    unittest.main()
