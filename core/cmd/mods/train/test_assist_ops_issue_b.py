# assist_ops_issue_b の試験。3 件の操作（評価の集計・反復推論のメモリ見積もり・索引の分割計画）の規格と、登録の名前を確かめる
import unittest

import assist_ops_issue_b


# 反復推論の見積もりで共通に使う入力（estimate は 4240 バイト、choose は上限 4600 で 5 ステップ）
_ITER_BASE = {
    "params": 1000,
    "bytes_per_param": 4,
    "batch": 2,
    "seq_len": 3,
    "hidden": 5,
    "shared_weights": True,
}


class TestIssueBOpsRegistry(unittest.TestCase):
    # {"責務":"登録の名前が固定の 3 件であることを確かめる","処理":["OPS の鍵を並べて比べる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_names_are_fixed(self):
        self.assertEqual(
            sorted(assist_ops_issue_b.OPS.keys()),
            sorted([
                "utility_bench_summary",
                "utility_iter_budget",
                "utility_ngram_plan",
            ]),
        )


class TestBenchSummaryOp(unittest.TestCase):
    # {"責務":"評価の集計操作の規格を確かめる","処理":["正しい入力で Markdown の表が返ることを確かめる","dict 以外と records の欠落の誤りを確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_happy_path_contains_mean_and_best(self):
        records = [
            {"task": "qa", "metric": "accuracy", "value": 0.5},
            {"task": "qa", "metric": "accuracy", "value": 0.7},
        ]
        out = assist_ops_issue_b.run_bench_summary({"records": records})
        self.assertIn("markdown", out)
        self.assertIn("| qa | accuracy | 0.6000 | 2 | 0.7000 |", out["markdown"])

    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_b.run_bench_summary([1, 2])

    def test_missing_records_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_b.run_bench_summary({})


class TestIterBudgetOp(unittest.TestCase):
    # {"責務":"反復推論のメモリ操作（見積もり・ステップ選択）の規格を確かめる","処理":["estimate と choose の正しい入力を確かめる","dict 以外、mode の欠落・未知の値、鍵の欠落の誤りを確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_estimate_happy_path(self):
        params = dict(_ITER_BASE, mode="estimate", steps_in_memory=2)
        self.assertEqual(assist_ops_issue_b.run_iter_budget(params), {"bytes": 4240})

    def test_choose_happy_path(self):
        params = dict(_ITER_BASE, mode="choose", limit_bytes=4600, max_steps=10)
        self.assertEqual(assist_ops_issue_b.run_iter_budget(params), {"steps": 5})

    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_b.run_iter_budget("estimate")

    def test_missing_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_b.run_iter_budget(dict(_ITER_BASE, steps_in_memory=2))

    def test_unknown_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_b.run_iter_budget(dict(_ITER_BASE, mode="other"))

    def test_missing_key_raises_value_error(self):
        # estimate に必要な steps_in_memory が無い
        with self.assertRaises(ValueError):
            assist_ops_issue_b.run_iter_budget(dict(_ITER_BASE, mode="estimate"))


class TestNgramPlanOp(unittest.TestCase):
    # {"責務":"索引の分割計画操作（計画・見積もり）の規格を確かめる","処理":["plan と estimate の正しい入力を確かめる","dict 以外、mode の欠落・未知の値、鍵の欠落の誤りを確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_plan_happy_path(self):
        out = assist_ops_issue_b.run_ngram_plan({"mode": "plan", "total_bytes": 10, "shard_limit_bytes": 4})
        self.assertEqual(out, {"plan": [[0, 4], [4, 8], [8, 10]], "problems": []})

    def test_plan_empty_reports_problem(self):
        out = assist_ops_issue_b.run_ngram_plan({"mode": "plan", "total_bytes": 0, "shard_limit_bytes": 4})
        self.assertEqual(out["plan"], [])
        self.assertEqual(out["problems"], ["計画が空です。"])

    def test_estimate_happy_path(self):
        out = assist_ops_issue_b.run_ngram_plan({"mode": "estimate", "n_entries": 10, "bytes_per_entry": 4, "overhead_ratio": 0.5})
        self.assertEqual(out, {"bytes": 60})

    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_b.run_ngram_plan(None)

    def test_missing_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_b.run_ngram_plan({"total_bytes": 10, "shard_limit_bytes": 4})

    def test_unknown_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_b.run_ngram_plan({"mode": "build"})

    def test_missing_key_raises_value_error(self):
        # plan に必要な shard_limit_bytes が無い
        with self.assertRaises(ValueError):
            assist_ops_issue_b.run_ngram_plan({"mode": "plan", "total_bytes": 10})


if __name__ == "__main__":
    unittest.main()
