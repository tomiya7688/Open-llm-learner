# neo_step_schedule の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"枠ごとの歩数割り当て、チェックポイントの番号、完了の判定、不正な入力の拒否を試験する"}}
import unittest

from neo_step_schedule import step_schedule


class StepScheduleTest(unittest.TestCase):
    # {"責務":{"StepScheduleTest":"step_schedule の正常な割り当てと、拒否する入力を試験する"}}

    # 試験名: 枠の合計が歩数に届けば、done が True になる
    def test_windows_cover_total_and_mark_done(self):
        # 10 歩を 4 歩の枠 3 つに割ると、最後の枠は 2 歩だけ進む
        result = step_schedule(10, [4, 4, 4], 3)
        self.assertEqual(result, {"runs": [4, 4, 2], "checkpoints": [3, 6, 9], "done": True})

    # 試験名: 枠が足りなければ、届いた分までで done は False になる
    def test_short_windows_leave_unfinished(self):
        # 枠の合計 8 歩で、10 歩には届かない
        result = step_schedule(10, [4, 4], 3)
        self.assertEqual(result, {"runs": [4, 4], "checkpoints": [3, 6], "done": False})

    # 試験名: 枠の歩数が多ければ、後ろの枠は 0 歩になる
    def test_extra_windows_get_zero_runs(self):
        # 7 歩で、2 つ目以降の枠は残りが無いので 0 歩
        result = step_schedule(7, [5, 5, 5], 10)
        self.assertEqual(result["runs"], [5, 2, 0])
        self.assertEqual(result["checkpoints"], [])
        self.assertTrue(result["done"])

    # 試験名: 1 つの枠の中でも、checkpoint_every の倍数ごとに番号が入る
    def test_checkpoints_inside_single_window(self):
        # 7 歩を 1 枠で進めると、2・4・6 歩目が保存点
        result = step_schedule(7, [7], 2)
        self.assertEqual(result, {"runs": [7], "checkpoints": [2, 4, 6], "done": True})

    # 試験名: 合計が 0 なら、どの枠も 0 歩で完了し、保存点は無い
    def test_zero_total_is_done_without_checkpoints(self):
        result = step_schedule(0, [5, 5], 2)
        self.assertEqual(result, {"runs": [0, 0], "checkpoints": [], "done": True})

    # 試験名: 枠が空の時は、合計 0 なら完了、1 以上なら未完了になる
    def test_empty_windows(self):
        self.assertEqual(step_schedule(0, [], 2), {"runs": [], "checkpoints": [], "done": True})
        self.assertEqual(step_schedule(5, [], 2), {"runs": [], "checkpoints": [], "done": False})

    # 試験名: 不正な値（負の歩数、0 以下の間隔、枠の負の歩数）は ValueError になる
    def test_invalid_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            step_schedule(-1, [1], 1)
        with self.assertRaises(ValueError):
            step_schedule(5, [1], 0)
        with self.assertRaises(ValueError):
            step_schedule(5, [2, -1], 1)

    # 試験名: 型が違う入力（文字列、bool、配列でない枠）は TypeError になる
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            step_schedule("3", [1], 1)
        with self.assertRaises(TypeError):
            step_schedule(True, [1], 1)
        with self.assertRaises(TypeError):
            step_schedule(3, (1, 2), 1)
        with self.assertRaises(TypeError):
            step_schedule(3, ["1"], 1)


if __name__ == "__main__":
    unittest.main()
