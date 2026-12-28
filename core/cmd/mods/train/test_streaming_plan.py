# streaming_plan の試験。層の逐次読込・LRU キャッシュ・LoRA 計画を、標準ライブラリの unittest で確かめる。
# {"責務":"plan_layer_stream・lru_cache・plan_lora_steps の結果と例外を試験する","処理":["正しい入力の計画や数値を確かめる","型や値の誤りが ValueError になることを確かめる"],"引数":{},"戻り値":"unittest の結果","副作用":"なし","エラー":"試験の失敗は unittest が報告する"}
import unittest

import streaming_plan as plan


# 試験に使う層の名前の列
_LAYERS = ["L0", "L1", "L2", "L3"]


# 層の逐次読込の計画（plan_layer_stream）の試験
class TestPlanLayerStream(unittest.TestCase):
    # window=1 では先読みなしで、1 層ずつ読んで直前を捨てる
    def test_window_one_loads_and_evicts_single_layer(self):
        steps = plan.plan_layer_stream(["A", "B", "C"], 1)
        self.assertEqual(steps[0], {"step": 0, "load": ["A"], "run": "A", "evict": []})
        self.assertEqual(steps[1], {"step": 1, "load": ["B"], "run": "B", "evict": ["A"]})
        self.assertEqual(steps[2], {"step": 2, "load": ["C"], "run": "C", "evict": ["B"]})

    # window=2 では最初に 2 層を読み、以後は窓の末尾だけを読む
    def test_window_two_prefetches_one_ahead(self):
        steps = plan.plan_layer_stream(_LAYERS, 2)
        self.assertEqual(steps[0]["load"], ["L0", "L1"])
        self.assertEqual(steps[1]["load"], ["L2"])
        self.assertEqual(steps[2]["load"], ["L3"])
        self.assertEqual(steps[3]["load"], [])
        self.assertEqual([s["evict"] for s in steps], [[], ["L0"], ["L1"], ["L2"]])

    # 窓が層の数以上なら、最初の step で全層を読み、以後は新しい読込はなく通過した層だけを捨てる
    def test_window_covering_all_loads_everything_first(self):
        steps = plan.plan_layer_stream(_LAYERS, 10)
        self.assertEqual(steps[0]["load"], _LAYERS)
        for step in steps[1:]:
            self.assertEqual(step["load"], [])
        self.assertEqual([s["evict"] for s in steps[1:]], [["L0"], ["L1"], ["L2"]])

    # run の順は入力の実行順と同じである
    def test_run_order_matches_execution_order(self):
        steps = plan.plan_layer_stream(_LAYERS, 3)
        self.assertEqual([s["run"] for s in steps], _LAYERS)

    # step の番号は 0 から順に振られる
    def test_step_numbers_are_sequential(self):
        steps = plan.plan_layer_stream(_LAYERS, 2)
        self.assertEqual([s["step"] for s in steps], [0, 1, 2, 3])

    # 層が 1 つだけなら、読んで実行するだけで捨てるものはない
    def test_single_layer_has_no_eviction(self):
        steps = plan.plan_layer_stream(["only"], 2)
        self.assertEqual(steps, [{"step": 0, "load": ["only"], "run": "only", "evict": []}])

    # 各層は一度だけ読まれ、常駐数は窓の大きさを超えない
    def test_each_layer_loaded_once_and_resident_bounded(self):
        window = 2
        steps = plan.plan_layer_stream(_LAYERS, window)
        resident = set()
        loaded = []
        for step in steps:
            resident.update(step["load"])
            loaded.extend(step["load"])
            resident.difference_update(step["evict"])
            self.assertLessEqual(len(resident), window)
        self.assertEqual(sorted(loaded), sorted(_LAYERS))
        self.assertEqual(len(loaded), len(set(loaded)))

    # 捨てられるのは、既に読まれていた層だけである
    def test_evicted_layers_were_loaded_before(self):
        steps = plan.plan_layer_stream(_LAYERS, 1)
        seen = set()
        for step in steps:
            seen.update(step["load"])
            for name in step["evict"]:
                self.assertIn(name, seen)

    # window が 0 なら ValueError になる
    def test_window_zero_raises(self):
        with self.assertRaises(ValueError):
            plan.plan_layer_stream(_LAYERS, 0)

    # window が真偽値なら整数として扱わず ValueError になる
    def test_window_bool_raises(self):
        with self.assertRaises(ValueError):
            plan.plan_layer_stream(_LAYERS, True)

    # window が文字列なら ValueError になる
    def test_window_string_raises(self):
        with self.assertRaises(ValueError):
            plan.plan_layer_stream(_LAYERS, "2")

    # window が小数なら ValueError になる
    def test_window_float_raises(self):
        with self.assertRaises(ValueError):
            plan.plan_layer_stream(_LAYERS, 2.0)

    # layers が空の list なら ValueError になる
    def test_empty_layers_raises(self):
        with self.assertRaises(ValueError):
            plan.plan_layer_stream([], 1)

    # layers が list でなければ ValueError になる
    def test_layers_tuple_raises(self):
        with self.assertRaises(ValueError):
            plan.plan_layer_stream(("A", "B"), 1)

    # 層の名前が文字列でなければ ValueError になる
    def test_non_string_layer_name_raises(self):
        with self.assertRaises(ValueError):
            plan.plan_layer_stream(["A", 3], 1)

    # 層の名前が空文字なら ValueError になる
    def test_empty_layer_name_raises(self):
        with self.assertRaises(ValueError):
            plan.plan_layer_stream(["A", ""], 1)

    # 同じ名前の層があれば ValueError になる
    def test_duplicate_layer_name_raises(self):
        with self.assertRaises(ValueError):
            plan.plan_layer_stream(["A", "B", "A"], 2)


# LRU キャッシュ（lru_cache）の試験
class TestLruCache(unittest.TestCase):
    # 容量 2 で、ヒットとミスと LRU の捨て方を確かめる
    def test_basic_hits_misses_and_eviction(self):
        result = plan.lru_cache(["a", "b", "a", "c", "b"], 2)
        self.assertEqual(result["hits"], 1)
        self.assertEqual(result["misses"], 4)
        self.assertEqual(result["resident"], ["c", "b"])

    # 容量 1 で鍵が全て違えば、全てミスになる
    def test_capacity_one_all_distinct_are_misses(self):
        result = plan.lru_cache(["a", "b", "c"], 1)
        self.assertEqual((result["hits"], result["misses"]), (0, 3))
        self.assertEqual(result["resident"], ["c"])

    # 同じ鍵が続けば、最初の 1 回だけミスになる
    def test_repeated_key_hits_after_first_miss(self):
        result = plan.lru_cache(["x"] * 5, 3)
        self.assertEqual((result["hits"], result["misses"]), (4, 1))
        self.assertEqual(result["resident"], ["x"])

    # resident は古い順に並ぶ
    def test_resident_order_is_oldest_first(self):
        result = plan.lru_cache(["a", "b", "c", "a"], 3)
        self.assertEqual(result["resident"], ["b", "c", "a"])

    # アクセスが空なら、ヒットもミスもなく常駐も空である
    def test_empty_accesses(self):
        result = plan.lru_cache([], 2)
        self.assertEqual(result, {"hits": 0, "misses": 0, "resident": []})

    # 容量が 0 なら ValueError になる
    def test_capacity_zero_raises(self):
        with self.assertRaises(ValueError):
            plan.lru_cache(["a"], 0)

    # accesses が list でなければ ValueError になる
    def test_accesses_tuple_raises(self):
        with self.assertRaises(ValueError):
            plan.lru_cache(("a", "b"), 2)

    # 鍵が文字列でなければ ValueError になる
    def test_non_string_key_raises(self):
        with self.assertRaises(ValueError):
            plan.lru_cache(["a", 1], 2)


# LoRA の計画（plan_lora_steps）の試験
class TestPlanLoraSteps(unittest.TestCase):
    # 2 つのモジュールの rank*(in+out) の合計と step 数を確かめる
    def test_sum_of_rank_times_in_plus_out(self):
        modules = [{"name": "q", "in": 4, "out": 8}, {"name": "v", "in": 4, "out": 2}]
        plan_result = plan.plan_lora_steps(modules, 2, 5)
        self.assertEqual(plan_result, {"trainable_params": 36, "per_step_params": 36, "steps": 5})

    # 1 つのモジュールでも式どおりに計算する
    def test_single_module(self):
        result = plan.plan_lora_steps([{"name": "o", "in": 10, "out": 10}], 1, 1)
        self.assertEqual(result["trainable_params"], 20)

    # rank が 0 なら ValueError になる
    def test_rank_zero_raises(self):
        with self.assertRaises(ValueError):
            plan.plan_lora_steps([{"name": "q", "in": 1, "out": 1}], 0, 1)

    # steps が 0 なら ValueError になる
    def test_steps_zero_raises(self):
        with self.assertRaises(ValueError):
            plan.plan_lora_steps([{"name": "q", "in": 1, "out": 1}], 1, 0)

    # modules が空なら ValueError になる
    def test_empty_modules_raises(self):
        with self.assertRaises(ValueError):
            plan.plan_lora_steps([], 1, 1)

    # モジュールに in が無ければ ValueError になる
    def test_missing_in_raises(self):
        with self.assertRaises(ValueError):
            plan.plan_lora_steps([{"name": "q", "out": 3}], 1, 1)

    # in が 0 なら ValueError になる
    def test_zero_in_raises(self):
        with self.assertRaises(ValueError):
            plan.plan_lora_steps([{"name": "q", "in": 0, "out": 3}], 1, 1)

    # モジュールが辞書でなければ ValueError になる
    def test_module_not_dict_raises(self):
        with self.assertRaises(ValueError):
            plan.plan_lora_steps(["q"], 1, 1)

    # name が空文字なら ValueError になる
    def test_empty_name_raises(self):
        with self.assertRaises(ValueError):
            plan.plan_lora_steps([{"name": "", "in": 1, "out": 1}], 1, 1)


if __name__ == "__main__":
    unittest.main()
