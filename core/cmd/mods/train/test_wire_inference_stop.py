"""wire_inference_stop の配信 op の試験です。"""

import unittest

from wire_inference_stop import OP_NAME, run


class WireInferenceStopTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_inference_stop_op")

    def test_stop_when_budget_reached(self):
        # 予算に達していれば確信度が低くても打ち切るか確かめる
        self.assertEqual(
            run({"tokens_used": 10, "budget": 10, "confidence": 0.0, "threshold": 0.9}),
            {"stop": True},
        )

    def test_stop_when_confidence_reaches_threshold(self):
        # 予算内でも確信度が閾値以上なら打ち切るか確かめる
        self.assertEqual(
            run({"tokens_used": 3, "budget": 10, "confidence": 0.9, "threshold": 0.9}),
            {"stop": True},
        )

    def test_continue_when_within_budget_and_below_threshold(self):
        # 予算内で確信度が閾値未満なら継続するか確かめる
        self.assertEqual(
            run({"tokens_used": 3, "budget": 10, "confidence": 0.5, "threshold": 0.9}),
            {"stop": False},
        )

    def test_result_matches_pure_function(self):
        # 戻り値が should_stop_inference の結果と一致するか確かめる
        from inference_stop import should_stop_inference

        params = {"tokens_used": 7, "budget": 10, "confidence": 0.8, "threshold": 0.8}
        expected = should_stop_inference(7, 10, 0.8, 0.8)
        self.assertEqual(run(params), {"stop": expected})

    def test_extra_keys_are_ignored(self):
        # 余分なキーは無視され、結果に影響しないか確かめる
        self.assertEqual(
            run({"tokens_used": 1, "budget": 10, "confidence": 0.1, "threshold": 0.9, "extra": 1}),
            {"stop": False},
        )

    def test_params_not_dict_raises_type_error(self):
        # params が dict でなければ TypeError にするか確かめる
        with self.assertRaises(TypeError):
            run([("tokens_used", 1)])

    def test_missing_required_key_raises_value_error(self):
        # 必須キーが一つでも無ければ ValueError にするか確かめる
        full = {"tokens_used": 1, "budget": 10, "confidence": 0.1, "threshold": 0.9}
        for key in full:
            partial = {k: v for k, v in full.items() if k != key}
            with self.subTest(missing=key):
                with self.assertRaises(ValueError):
                    run(partial)

    def test_invalid_value_propagates_value_error(self):
        # 値の範囲の誤りは ValueError のまま伝えるか確かめる
        with self.assertRaises(ValueError):
            run({"tokens_used": -1, "budget": 10, "confidence": 0.1, "threshold": 0.9})

    def test_invalid_type_propagates_type_error(self):
        # 値の型の誤りは TypeError のまま伝えるか確かめる
        with self.assertRaises(TypeError):
            run({"tokens_used": True, "budget": 10, "confidence": 0.1, "threshold": 0.9})


if __name__ == "__main__":
    unittest.main()
