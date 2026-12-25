"""Issue #170 の補助操作（assist_ops_issue_m）の試験。"""

import unittest

from assist_ops_issue_m import OPS, run_budget_best, run_pareto


# {"責務":"補助操作の登録と引数検証を検証する試験群","処理":["操作名の対応表を確認する","正常系の結果形式を確認する","引数の型や不足を確認する"],"引数":{},"戻り値":"なし（unittest が結果を集計する）","エラー":"なし"}
class AssistOpsIssueMTest(unittest.TestCase):

    # {"責務":"操作名の対応表が期待どおりか検証する","処理":["OPS のキーを集める","2つの操作名が揃っていることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_ops_registry_has_two_operations(self):
        self.assertEqual(set(OPS.keys()), {"utility_pareto", "utility_budget_best"})
        self.assertIs(OPS["utility_pareto"], run_pareto)
        self.assertIs(OPS["utility_budget_best"], run_budget_best)

    # {"責務":"run_pareto がパレート解を返すことを検証する","処理":["トレードオフのある点群を渡す","front キーに非支配解だけが入ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_run_pareto_returns_front(self):
        params = {
            "points": [{"acc": 0.9, "cost": 10}, {"acc": 0.5, "cost": 1}, {"acc": 0.4, "cost": 5}],
            "objectives": [["acc", "max"], ["cost", "min"]],
        }
        result = run_pareto(params)
        self.assertEqual(result, {"front": [{"acc": 0.9, "cost": 10}, {"acc": 0.5, "cost": 1}]})

    # {"責務":"run_pareto が dict 以外の引数を拒否することを検証する","処理":["list を渡す","TypeError が出ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_run_pareto_rejects_non_dict(self):
        with self.assertRaises(TypeError):
            run_pareto([1, 2, 3])

    # {"責務":"run_pareto が必須キーの不足を拒否することを検証する","処理":["objectives を省いて渡す","ValueError が出ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_run_pareto_missing_objectives_raises(self):
        with self.assertRaises(ValueError):
            run_pareto({"points": [{"acc": 1}]})

    # {"責務":"run_budget_best が予算内の最良点を返すことを検証する","処理":["予算内の点から精度最大の点を求める","best キーにその点が入ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_run_budget_best_returns_best(self):
        params = {
            "points": [{"id": 1, "acc": 0.9, "cost": 10}, {"id": 2, "acc": 0.6, "cost": 3}],
            "limits": {"cost": 5},
            "objective_key": "acc",
            "direction": "max",
        }
        self.assertEqual(run_budget_best(params), {"best": {"id": 2, "acc": 0.6, "cost": 3}})

    # {"責務":"予算内に点が無い時に best が None になることを検証する","処理":["全点が上限を超える引数を渡す","best が None になることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_run_budget_best_none_when_nothing_fits(self):
        params = {"points": [{"cost": 9}], "limits": {"cost": 1}, "objective_key": "cost", "direction": "min"}
        self.assertEqual(run_budget_best(params), {"best": None})

    # {"責務":"run_budget_best の必須キー不足を拒否することを検証する","処理":["direction を省いて渡す","ValueError が出ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_run_budget_best_missing_key_raises(self):
        with self.assertRaises(ValueError):
            run_budget_best({"points": [], "limits": {}, "objective_key": "acc"})

    # {"責務":"run_budget_best が dict 以外の引数を拒否することを検証する","処理":["文字列を渡す","TypeError が出ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_run_budget_best_rejects_non_dict(self):
        with self.assertRaises(TypeError):
            run_budget_best("not a dict")


if __name__ == "__main__":
    unittest.main()
