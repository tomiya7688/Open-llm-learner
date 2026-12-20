"""eta_estimate.estimate_eta の単体試験。"""

import unittest

from eta_estimate import estimate_eta


class EstimateEtaTest(unittest.TestCase):
    # 正常: 1 ステップ 2 秒で 5 ステップ完了、残り 5 ステップなら残り 10 秒。
    def test_remaining_seconds_from_average_step_time(self):
        self.assertEqual(estimate_eta(5, 10, 10.0), 10.0)

    # 正常: 完了が 0 なら平均が求められないので None。
    def test_none_when_no_steps_done(self):
        self.assertIsNone(estimate_eta(0, 10, 0.0))

    # 境界: 全ステップ完了なら残りは 0.0。
    def test_zero_when_all_steps_done(self):
        self.assertEqual(estimate_eta(10, 10, 42.0), 0.0)

    # 正常: 戻り値は float。int の経過秒も受け付ける。
    def test_returns_float_for_int_elapsed(self):
        result = estimate_eta(1, 4, 3)
        self.assertIsInstance(result, float)
        self.assertEqual(result, 9.0)

    # 不正: done_steps が total_steps を超えると ValueError。
    def test_done_steps_above_total_raises_value_error(self):
        with self.assertRaises(ValueError):
            estimate_eta(11, 10, 1.0)

    # 不正: done_steps が負なら ValueError。
    def test_negative_done_steps_raises_value_error(self):
        with self.assertRaises(ValueError):
            estimate_eta(-1, 10, 1.0)

    # 不正: total_steps が 1 未満なら ValueError。
    def test_total_steps_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            estimate_eta(0, 0, 1.0)

    # 不正: elapsed_s が負、または有限でなければ ValueError。
    def test_invalid_elapsed_raises_value_error(self):
        with self.assertRaises(ValueError):
            estimate_eta(1, 2, -1.0)
        with self.assertRaises(ValueError):
            estimate_eta(1, 2, float("nan"))
        with self.assertRaises(ValueError):
            estimate_eta(1, 2, float("inf"))

    # 不正: bool は数値として扱わず TypeError。
    def test_bool_arguments_raise_type_error(self):
        with self.assertRaises(TypeError):
            estimate_eta(True, 10, 1.0)
        with self.assertRaises(TypeError):
            estimate_eta(1, False, 1.0)
        with self.assertRaises(TypeError):
            estimate_eta(1, 10, True)

    # 不正: 型違い（str・float の steps など）は TypeError。
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            estimate_eta("1", 10, 1.0)
        with self.assertRaises(TypeError):
            estimate_eta(1.0, 10, 1.0)
        with self.assertRaises(TypeError):
            estimate_eta(1, 10, "1.0")


if __name__ == "__main__":
    unittest.main()
