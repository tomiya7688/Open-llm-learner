# 同時通訳パイプラインの実行器（interp_pipeline.py）の試験（U3505）。段の流れ、区間ごとの失敗の扱い、時間と件数、入力の拒否を確かめる。
import unittest

import interp_pipeline


# {"責務":"テスト用に、呼ばれた回数を数える段の関数を作る"}
def _counter(calls, label, fn):
    def wrapped(x):
        calls.append(label)
        return fn(x)
    return wrapped


# {"責務":"run_pipeline の正常系、区間ごとの失敗の扱い、時間と件数を確かめる"}
class RunPipelineTest(unittest.TestCase):

    # {"責務":{"test_stages_chain_outputs":"前の段の出力が次の段の入力になり、区間ごとの最後の出力が results に入ることを確かめる"}}
    def test_stages_chain_outputs(self):
        stages = [("double", lambda x: x * 2), ("inc", lambda x: x + 1)]
        out = interp_pipeline.run_pipeline(stages, [1, 2, 3])
        self.assertEqual(out["results"], [3, 5, 7])
        self.assertEqual(out["errors"], [])

    # {"責務":{"test_stats_time_and_count":"段ごとに name・件数・時間（0 以上の float）が段の順に入ることを確かめる"}}
    def test_stats_time_and_count(self):
        stages = [("a", lambda x: x), ("b", lambda x: x)]
        out = interp_pipeline.run_pipeline(stages, ["x", "y"])
        self.assertEqual([s["name"] for s in out["stats"]], ["a", "b"])
        self.assertEqual([s["count"] for s in out["stats"]], [2, 2])
        for s in out["stats"]:
            self.assertIsInstance(s["seconds"], float)
            self.assertGreaterEqual(s["seconds"], 0.0)

    # {"責務":{"test_error_only_that_segment":"ある段が一つの区間で失敗しても、その区間だけ error になり、次の区間は続くことを確かめる"}}
    def test_error_only_that_segment(self):
        def fail_on_two(x):
            if x == 2:
                raise RuntimeError("壊れた区間")
            return x * 10
        out = interp_pipeline.run_pipeline([("f", fail_on_two)], [1, 2, 3])
        self.assertEqual(out["results"], [10, None, 30])
        self.assertEqual(len(out["errors"]), 1)
        self.assertEqual(out["errors"][0]["segment"], 1)
        self.assertEqual(out["errors"][0]["stage"], "f")
        self.assertIn("RuntimeError", out["errors"][0]["error"])

    # {"責務":{"test_later_stages_skipped_for_failed_segment":"失敗した区間には後続の段が呼ばれず、他の区間では呼ばれることを確かめる"}}
    def test_later_stages_skipped_for_failed_segment(self):
        calls = []

        def boom(x):
            if x == "bad":
                raise ValueError("失敗")
            return x
        stages = [("first", _counter(calls, "first", boom)), ("second", _counter(calls, "second", lambda x: x))]
        out = interp_pipeline.run_pipeline(stages, ["ok", "bad"])
        self.assertEqual(out["results"], ["ok", None])
        # "bad" の区間では second は呼ばれない
        self.assertEqual(calls, ["first", "second", "first"])
        self.assertEqual(out["stats"][1]["count"], 1)
        self.assertEqual(out["stats"][0]["count"], 1)

    # {"責務":{"test_error_in_middle_stage":"途中の段で失敗すると、その段の名前が errors に入ることを確かめる"}}
    def test_error_in_middle_stage(self):
        def bad(x):
            raise KeyError("鍵")
        stages = [("a", lambda x: x), ("mid", bad), ("c", lambda x: x)]
        out = interp_pipeline.run_pipeline(stages, [1])
        self.assertEqual(out["errors"][0]["stage"], "mid")
        self.assertIsNone(out["results"][0])
        self.assertEqual(out["stats"][2]["count"], 0)

    # {"責務":{"test_empty_segments":"区間が空なら results と errors が空で、件数は 0 になることを確かめる"}}
    def test_empty_segments(self):
        out = interp_pipeline.run_pipeline([("a", lambda x: x)], [])
        self.assertEqual(out["results"], [])
        self.assertEqual(out["errors"], [])
        self.assertEqual(out["stats"][0]["count"], 0)

    # {"責務":{"test_no_stages_passes_through":"段が無ければ、区間がそのまま results に入ることを確かめる"}}
    def test_no_stages_passes_through(self):
        out = interp_pipeline.run_pipeline([], ["x", "y"])
        self.assertEqual(out["results"], ["x", "y"])
        self.assertEqual(out["stats"], [])

    # {"責務":{"test_tuple_inputs_accepted":"stages と segments が tuple でも動くことを確かめる"}}
    def test_tuple_inputs_accepted(self):
        out = interp_pipeline.run_pipeline((("a", lambda x: x + 1),), (1, 2))
        self.assertEqual(out["results"], [2, 3])

    # {"責務":{"test_invalid_stages_raise":"段の形が不正な場合に例外になることを確かめる"}}
    def test_invalid_stages_raise(self):
        with self.assertRaises(TypeError):
            interp_pipeline.run_pipeline({"a": lambda x: x}, [1])
        with self.assertRaises(ValueError):
            interp_pipeline.run_pipeline([("a",)], [1])
        with self.assertRaises(ValueError):
            interp_pipeline.run_pipeline([("", lambda x: x)], [1])
        with self.assertRaises(ValueError):
            interp_pipeline.run_pipeline([(1, lambda x: x)], [1])
        with self.assertRaises(TypeError):
            interp_pipeline.run_pipeline([("a", "not callable")], [1])

    # {"責務":{"test_invalid_segments_raise":"segments が list・tuple でない場合に TypeError になることを確かめる"}}
    def test_invalid_segments_raise(self):
        with self.assertRaises(TypeError):
            interp_pipeline.run_pipeline([("a", lambda x: x)], "abc")

    # {"責務":{"test_keyboard_interrupt_not_swallowed":"Exception 以外の例外（KeyboardInterrupt）は記録されず、そのまま投げられることを確かめる"}}
    def test_keyboard_interrupt_not_swallowed(self):
        def interrupt(x):
            raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            interp_pipeline.run_pipeline([("a", interrupt)], [1])


# {"責務":"run_pipeline の境界（段が空・区間が空・区間ごとの例外）の挙動を確かめる"}
class RunPipelineBoundaryTest(unittest.TestCase):

    # {"責務":{"test_empty_stages_and_segments":"段も区間も空なら、results・errors・stats がすべて空の list になることを確かめる"}}
    def test_empty_stages_and_segments(self):
        out = interp_pipeline.run_pipeline([], [])
        self.assertEqual(out, {"results": [], "errors": [], "stats": []})

    # {"責務":{"test_empty_stages_tuple_segments_pass_through":"段が空で区間が tuple のとき、区間の値が list の results に入り、errors と stats が空になることを確かめる"}}
    def test_empty_stages_tuple_segments_pass_through(self):
        out = interp_pipeline.run_pipeline((), (1, "a", None))
        self.assertEqual(out["results"], [1, "a", None])
        self.assertEqual(out["errors"], [])
        self.assertEqual(out["stats"], [])

    # {"責務":{"test_empty_segments_stats_are_zero":"区間が空のとき、段ごとの name は残り、count は 0、seconds は 0.0 になることを確かめる"}}
    def test_empty_segments_stats_are_zero(self):
        out = interp_pipeline.run_pipeline([("a", lambda x: x), ("b", lambda x: x)], [])
        self.assertEqual([s["name"] for s in out["stats"]], ["a", "b"])
        self.assertEqual([s["count"] for s in out["stats"]], [0, 0])
        self.assertEqual([s["seconds"] for s in out["stats"]], [0.0, 0.0])

    # {"責務":{"test_empty_segments_call_no_stage":"区間が空のとき、どの段の関数も呼ばれないことを確かめる"}}
    def test_empty_segments_call_no_stage(self):
        calls = []
        stages = [("a", _counter(calls, "a", lambda x: x)), ("b", _counter(calls, "b", lambda x: x))]
        out = interp_pipeline.run_pipeline(stages, ())
        self.assertEqual(calls, [])
        self.assertEqual(out["results"], [])

    # {"責務":{"test_exception_in_first_segment_rest_run_all_stages":"最初の区間で段が例外を投げても、次の区間は全段を通って処理されることを確かめる"}}
    def test_exception_in_first_segment_rest_run_all_stages(self):
        calls = []

        def fail_on_zero(x):
            if x == 0:
                raise RuntimeError("先頭の区間")
            return x * 10
        stages = [("f", fail_on_zero), ("g", _counter(calls, "g", lambda x: x + 1))]
        out = interp_pipeline.run_pipeline(stages, [0, 1, 2])
        self.assertEqual(out["results"], [None, 11, 21])
        self.assertEqual(out["errors"], [{"segment": 0, "stage": "f", "error": "RuntimeError: 先頭の区間"}])
        # 失敗した区間の後続の段 g は呼ばれず、次の二つの区間では呼ばれる
        self.assertEqual(calls, ["g", "g"])
        self.assertEqual([s["count"] for s in out["stats"]], [2, 2])

    # {"責務":{"test_exceptions_in_several_segments_each_recorded":"複数の区間で例外が起きても、それぞれが区間ごとに記録され、間の区間は処理されることを確かめる"}}
    def test_exceptions_in_several_segments_each_recorded(self):
        def fail_on_even(x):
            if x % 2 == 0:
                raise ValueError("偶数")
            return x * 10
        out = interp_pipeline.run_pipeline([("f", fail_on_even)], [1, 2, 3, 4])
        self.assertEqual(out["results"], [10, None, 30, None])
        self.assertEqual([e["segment"] for e in out["errors"]], [1, 3])
        self.assertEqual([s["count"] for s in out["stats"]], [2])

    # {"責務":{"test_exception_in_last_segment_keeps_earlier_results":"最後の区間で例外が起きても、それより前の区間の結果が失われないことを確かめる"}}
    def test_exception_in_last_segment_keeps_earlier_results(self):
        def fail_on_two(x):
            if x == 2:
                raise KeyError("末尾")
            return x * 10
        out = interp_pipeline.run_pipeline([("f", fail_on_two)], [1, 2])
        self.assertEqual(out["results"], [10, None])
        self.assertEqual(len(out["errors"]), 1)
        self.assertEqual(out["errors"][0]["segment"], 1)


if __name__ == "__main__":
    unittest.main()
