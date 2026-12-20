"""inference_stop.should_stop_inference の単体試験。"""

import unittest

from inference_stop import should_stop_inference


class ShouldStopInferenceTest(unittest.TestCase):
    # 打ち切り: トークン数が予算に達していれば、確信度が低くても打ち切る。
    def test_stops_when_budget_reached_regardless_of_confidence(self):
        self.assertTrue(should_stop_inference(10, 10, 0.0, 0.9))

    # 打ち切り: トークン数が予算を超えていても打ち切る。
    def test_stops_when_budget_exceeded(self):
        self.assertTrue(should_stop_inference(11, 10, 0.0, 0.9))

    # 打ち切り: 予算内でも確信度が閾値以上なら打ち切る。
    def test_stops_when_confidence_at_or_above_threshold(self):
        self.assertTrue(should_stop_inference(3, 10, 0.8, 0.8))
        self.assertTrue(should_stop_inference(3, 10, 0.95, 0.8))

    # 継続: 予算内で確信度が閾値未満なら継続する。
    def test_continues_when_confidence_below_threshold_within_budget(self):
        self.assertFalse(should_stop_inference(3, 10, 0.79, 0.8))

    # 継続: トークン数 0 で確信度が閾値未満なら継続する。
    def test_continues_at_zero_tokens(self):
        self.assertFalse(should_stop_inference(0, 1, 0.1, 0.5))

    # 境界: 予算 1 でトークン数 0 なら予算内として扱う。
    def test_budget_one_with_zero_tokens_is_within_budget(self):
        self.assertFalse(should_stop_inference(0, 1, 0.0, 0.5))
        self.assertTrue(should_stop_inference(1, 1, 0.0, 0.5))

    # 境界: 確信度・閾値が 0 と 1 の端でも受け付ける。
    def test_accepts_boundary_values_of_confidence_and_threshold(self):
        self.assertTrue(should_stop_inference(0, 5, 0.0, 0.0))
        self.assertFalse(should_stop_inference(0, 5, 0.0, 1.0))
        self.assertTrue(should_stop_inference(0, 5, 1.0, 1.0))

    # 境界: 整数の確信度・閾値も数値として受け付ける。
    def test_accepts_int_confidence_and_threshold(self):
        self.assertTrue(should_stop_inference(0, 5, 1, 1))
        self.assertFalse(should_stop_inference(0, 5, 0, 1))

    # 不正: budget が 1 未満は ValueError。
    def test_budget_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            should_stop_inference(0, 0, 0.5, 0.5)
        with self.assertRaises(ValueError):
            should_stop_inference(0, -3, 0.5, 0.5)

    # 不正: confidence が 0〜1 の外、または有限でない場合は ValueError。
    def test_confidence_out_of_range_raises_value_error(self):
        for value in (-0.1, 1.1, float("nan"), float("inf")):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    should_stop_inference(0, 5, value, 0.5)

    # 不正: threshold が 0〜1 の外、または有限でない場合は ValueError。
    def test_threshold_out_of_range_raises_value_error(self):
        for value in (-0.1, 1.1, float("nan"), float("inf")):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    should_stop_inference(0, 5, 0.5, value)

    # 不正: tokens_used が負なら ValueError。
    def test_negative_tokens_raises_value_error(self):
        with self.assertRaises(ValueError):
            should_stop_inference(-1, 5, 0.5, 0.5)

    # 型: 整数引数に float や文字列を渡すと TypeError。
    def test_non_int_tokens_or_budget_raises_type_error(self):
        with self.assertRaises(TypeError):
            should_stop_inference(1.0, 5, 0.5, 0.5)
        with self.assertRaises(TypeError):
            should_stop_inference(1, "5", 0.5, 0.5)

    # 型: bool は int として扱わず TypeError。
    def test_bool_arguments_raise_type_error(self):
        with self.assertRaises(TypeError):
            should_stop_inference(True, 5, 0.5, 0.5)
        with self.assertRaises(TypeError):
            should_stop_inference(1, False, 0.5, 0.5)
        with self.assertRaises(TypeError):
            should_stop_inference(1, 5, True, 0.5)
        with self.assertRaises(TypeError):
            should_stop_inference(1, 5, 0.5, False)

    # 型: 確信度・閾値に数値以外を渡すと TypeError。
    def test_non_numeric_confidence_or_threshold_raises_type_error(self):
        with self.assertRaises(TypeError):
            should_stop_inference(1, 5, "0.5", 0.5)
        with self.assertRaises(TypeError):
            should_stop_inference(1, 5, 0.5, None)


if __name__ == "__main__":
    unittest.main()
