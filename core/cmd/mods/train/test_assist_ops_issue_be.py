# assist_ops_issue_be の試験。3 つの計画の op を、標準ライブラリの unittest で確かめる。
# {"責務":"OPS の登録と各 run_* の入出力・例外を試験する","処理":["op 名が登録されていることを確かめる","正しい要求が期待の結果を返すことを確かめる","項目の欠落・型の誤り・値の誤りが例外になることを確かめる"],"引数":{},"戻り値":"unittest の結果","副作用":"なし","エラー":"試験の失敗は unittest が報告する"}
import unittest

import assist_ops_issue_be as op
import streaming_plan


# 試験に使う要求の見本（層の逐次読込）
_STREAM_PARAMS = {"layers": ["L0", "L1", "L2"], "window": 2}

# 試験に使う要求の見本（専門家キャッシュ）
_CACHE_PARAMS = {"accesses": ["a", "b", "a", "c"], "capacity": 2}

# 試験に使う要求の見本（LoRA 計画）
_LORA_PARAMS = {
    "modules": [{"name": "q", "in": 4, "out": 8}],
    "rank": 2,
    "steps": 3,
}


# op の登録の試験
class TestOpRegistration(unittest.TestCase):
    # 3 つの op 名が OPS に登録されていることを確かめる
    def test_three_op_names_registered(self):
        self.assertEqual(
            sorted(op.OPS),
            ["utility_expert_cache", "utility_layer_stream", "utility_lora_plan"],
        )

    # 登録された関数が、それぞれの run_* と同じものであることを確かめる
    def test_registered_functions_match(self):
        self.assertIs(op.OPS["utility_layer_stream"], op.run_layer_stream)
        self.assertIs(op.OPS["utility_expert_cache"], op.run_expert_cache)
        self.assertIs(op.OPS["utility_lora_plan"], op.run_lora_plan)


# 層の逐次読込の op（run_layer_stream）の試験
class TestRunLayerStream(unittest.TestCase):
    # 正しい要求から steps が返り、streaming_plan の結果と一致する
    def test_returns_steps_matching_plan(self):
        result = op.run_layer_stream(_STREAM_PARAMS)
        self.assertEqual(result["steps"], streaming_plan.plan_layer_stream(["L0", "L1", "L2"], 2))

    # layers の項目が無ければ ValueError になる
    def test_missing_layers_raises(self):
        with self.assertRaises(ValueError):
            op.run_layer_stream({"window": 2})

    # window の項目が無ければ ValueError になる
    def test_missing_window_raises(self):
        with self.assertRaises(ValueError):
            op.run_layer_stream({"layers": ["L0"]})

    # window が 0 なら、値の誤りとして ValueError になる
    def test_invalid_window_value_raises(self):
        with self.assertRaises(ValueError):
            op.run_layer_stream({"layers": ["L0"], "window": 0})


# 専門家キャッシュの op（run_expert_cache）の試験
class TestRunExpertCache(unittest.TestCase):
    # 正しい要求から result が返り、hits と misses が期待どおりになる
    def test_returns_result_with_counts(self):
        result = op.run_expert_cache(_CACHE_PARAMS)["result"]
        self.assertEqual((result["hits"], result["misses"]), (1, 3))
        self.assertEqual(result["resident"], ["a", "c"])

    # capacity の項目が無ければ ValueError になる
    def test_missing_capacity_raises(self):
        with self.assertRaises(ValueError):
            op.run_expert_cache({"accesses": ["a"]})

    # accesses の項目が無ければ ValueError になる
    def test_missing_accesses_raises(self):
        with self.assertRaises(ValueError):
            op.run_expert_cache({"capacity": 1})


# LoRA 計画の op（run_lora_plan）の試験
class TestRunLoraPlan(unittest.TestCase):
    # 正しい要求から plan が返り、数値が式どおりになる
    def test_returns_plan_with_expected_numbers(self):
        plan = op.run_lora_plan(_LORA_PARAMS)["plan"]
        self.assertEqual(plan, {"trainable_params": 24, "per_step_params": 24, "steps": 3})

    # rank の項目が無ければ ValueError になる
    def test_missing_rank_raises(self):
        with self.assertRaises(ValueError):
            op.run_lora_plan({"modules": _LORA_PARAMS["modules"], "steps": 1})


# 要求の型の試験（3 つの op に共通）
class TestParamsType(unittest.TestCase):
    # params が辞書でなければ、どの op も TypeError になる
    def test_non_dict_params_raise_type_error(self):
        for run in (op.run_layer_stream, op.run_expert_cache, op.run_lora_plan):
            with self.subTest(run=run.__name__):
                with self.assertRaises(TypeError):
                    run(["not", "dict"])


if __name__ == "__main__":
    unittest.main()
