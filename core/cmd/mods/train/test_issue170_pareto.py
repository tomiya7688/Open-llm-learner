"""Issue #170 のパレート解・予算判定の試験。"""

import unittest

from issue170_pareto import best_under_budget, dominates, pareto_front, within_budget

MAX_MIN = [("acc", "max"), ("cost", "min")]


# {"責務":"パレート解と予算判定の振る舞いを検証する試験群","処理":["支配判定の正常系と異常系を確認する","パレート解の抽出を確認する","予算判定と最良解の選択を確認する"],"引数":{},"戻り値":"なし（unittest が結果を集計する）","エラー":"なし"}
class ParetoTest(unittest.TestCase):

    # {"責務":"最大化の項目で支配を判定する","処理":["両方の値が a の方が良い点を用意する","a が b を支配することを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_dominates_max_true(self):
        self.assertTrue(dominates({"acc": 0.9, "cost": 1}, {"acc": 0.8, "cost": 1}, [("acc", "max"), ("cost", "min")]))

    # {"責務":"同じ点同士は支配しないことを検証する","処理":["全項目が同値の2点を用意する","どちらも支配しないことを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_dominates_equal_points_false(self):
        a = {"acc": 0.5, "cost": 2}
        b = {"acc": 0.5, "cost": 2}
        self.assertFalse(dominates(a, b, MAX_MIN))
        self.assertFalse(dominates(b, a, MAX_MIN))

    # {"責務":"最小化の項目で支配を判定する","処理":["cost が小さい点が支配することを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_dominates_min_direction(self):
        self.assertTrue(dominates({"cost": 1}, {"cost": 3}, [("cost", "min")]))
        self.assertFalse(dominates({"cost": 3}, {"cost": 1}, [("cost", "min")]))

    # {"責務":"トレードオフの関係では互いに支配しないことを検証する","処理":["精度は高いがコストも高い点と、その逆の点を用意する","両方向とも支配しないことを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_dominates_tradeoff_neither(self):
        a = {"acc": 0.9, "cost": 10}
        b = {"acc": 0.5, "cost": 1}
        self.assertFalse(dominates(a, b, MAX_MIN))
        self.assertFalse(dominates(b, a, MAX_MIN))

    # {"責務":"支配判定で不足キーを検出することを検証する","処理":["片方の点に cost が無い状態で判定する","ValueError が出ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_dominates_missing_key_raises(self):
        with self.assertRaises(ValueError):
            dominates({"acc": 1}, {"acc": 0, "cost": 1}, MAX_MIN)

    # {"責務":"不正な方向を拒否することを検証する","処理":["方向に up を指定する","ValueError が出ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_dominates_bad_direction_raises(self):
        with self.assertRaises(ValueError):
            dominates({"acc": 1}, {"acc": 0}, [("acc", "up")])

    # {"責務":"空の目的関数を拒否することを検証する","処理":["目的関数に空 list を渡す","ValueError が出ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_dominates_empty_objectives_raises(self):
        with self.assertRaises(ValueError):
            dominates({"acc": 1}, {"acc": 0}, [])

    # {"責務":"パレート解の基本的な抽出を検証する","処理":["精度とコストのトレードオフを含む点群を用意する","支配される点が除かれることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_pareto_front_basic(self):
        points = [
            {"name": "A", "acc": 0.9, "cost": 10},
            {"name": "B", "acc": 0.8, "cost": 12},
            {"name": "C", "acc": 0.5, "cost": 1},
            {"name": "D", "acc": 0.4, "cost": 5},
        ]
        names = [p["name"] for p in pareto_front(points, MAX_MIN)]
        self.assertEqual(names, ["A", "C"])

    # {"責務":"空の入力で空の結果を返すことを検証する","処理":["空 list を渡す","空 list が返ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_pareto_front_empty(self):
        self.assertEqual(pareto_front([], MAX_MIN), [])

    # {"責務":"パレート解が入力の順序を保つことを検証する","処理":["逆順に並んだ非支配の点群を用意する","入力と同じ順序で返ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_pareto_front_keeps_input_order(self):
        points = [{"acc": 0.1, "cost": 1}, {"acc": 0.5, "cost": 5}, {"acc": 0.9, "cost": 9}]
        self.assertEqual(pareto_front(points, MAX_MIN), points)

    # {"責務":"同値の点が両方残ることを検証する","処理":["同じ値の2点を用意する","両方が結果に残ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_pareto_front_keeps_duplicates(self):
        points = [{"acc": 1, "cost": 1}, {"acc": 1, "cost": 1}]
        self.assertEqual(len(pareto_front(points, MAX_MIN)), 2)

    # {"責務":"点が1つだけの場合を検証する","処理":["点を1つ渡す","その点だけが返ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_pareto_front_single_point(self):
        points = [{"acc": 0, "cost": 0}]
        self.assertEqual(pareto_front(points, MAX_MIN), points)

    # {"責務":"パレート解で不足キーを検出することを検証する","処理":["cost が無い点を含めて渡す","ValueError が出ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_pareto_front_missing_key_raises(self):
        with self.assertRaises(ValueError):
            pareto_front([{"acc": 1, "cost": 1}, {"acc": 2}], MAX_MIN)

    # {"責務":"最大化と最小化を混ぜた目的関数を検証する","処理":["最小化の項目だけで最良の点を含む点群を用意する","その点だけが残ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_pareto_front_single_objective_min(self):
        points = [{"cost": 3}, {"cost": 1}, {"cost": 2}]
        self.assertEqual(pareto_front(points, [("cost", "min")]), [{"cost": 1}])

    # {"責務":"予算内の判定を検証する","処理":["上限を超える点と超えない点を用意する","上限以下の点だけが残ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_within_budget_filters(self):
        points = [{"cost": 1}, {"cost": 5}, {"cost": 3}]
        self.assertEqual(within_budget(points, {"cost": 3}), [{"cost": 1}, {"cost": 3}])

    # {"責務":"上限ちょうどの値が含まれることを検証する","処理":["値が上限と等しい点を用意する","その点が残ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_within_budget_boundary_included(self):
        self.assertEqual(within_budget([{"cost": 2}], {"cost": 2}), [{"cost": 2}])

    # {"責務":"予算判定で不足キーを検出することを検証する","処理":["上限キーを持たない点を渡す","ValueError が出ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_within_budget_missing_key_raises(self):
        with self.assertRaises(ValueError):
            within_budget([{"acc": 1}], {"cost": 2})

    # {"責務":"上限が空の場合に全点が通ることを検証する","処理":["上限 dict を空にする","全点が返ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_within_budget_empty_limits_keeps_all(self):
        points = [{"cost": 1}, {"cost": 9}]
        self.assertEqual(within_budget(points, {}), points)

    # {"責務":"予算内で最大の目的値の点を選ぶことを検証する","処理":["予算内の点から精度最大の点を選ぶ","予算を超える高精度の点が除かれることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_best_under_budget_max(self):
        points = [{"id": 1, "acc": 0.9, "cost": 10}, {"id": 2, "acc": 0.7, "cost": 2}, {"id": 3, "acc": 0.8, "cost": 4}]
        best = best_under_budget(points, {"cost": 5}, "acc", "max")
        self.assertEqual(best["id"], 3)

    # {"責務":"予算内で最小の目的値の点を選ぶことを検証する","処理":["予算内の点からコスト最小の点を選ぶ","その点が選ばれることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_best_under_budget_min(self):
        points = [{"id": 1, "cost": 4}, {"id": 2, "cost": 2}, {"id": 3, "cost": 9}]
        best = best_under_budget(points, {"cost": 5}, "cost", "min")
        self.assertEqual(best["id"], 2)

    # {"責務":"同値のときは先に出た点を残すことを検証する","処理":["同じ目的値の2点を用意する","先頭の点が返ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_best_under_budget_tie_keeps_first(self):
        points = [{"id": "first", "acc": 1}, {"id": "second", "acc": 1}]
        self.assertEqual(best_under_budget(points, {}, "acc", "max")["id"], "first")

    # {"責務":"予算内に点が無い場合に None を返すことを検証する","処理":["全点が上限を超える状態を用意する","None が返ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_best_under_budget_none(self):
        self.assertIsNone(best_under_budget([{"cost": 9}], {"cost": 1}, "cost", "min"))

    # {"責務":"不正な方向を拒否することを検証する","処理":["方向に上下以外の値を渡す","ValueError が出ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_best_under_budget_bad_direction_raises(self):
        with self.assertRaises(ValueError):
            best_under_budget([{"acc": 1}], {}, "acc", "up")

    # {"責務":"点が dict でない場合に型エラーになることを検証する","処理":["数値だけの点を渡す","TypeError が出ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_non_dict_point_raises_type_error(self):
        with self.assertRaises(TypeError):
            pareto_front([1, 2], MAX_MIN)

    # {"責務":"数値でない値を拒否することを検証する","処理":["文字列の値を含む点を渡す","ValueError が出ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_non_numeric_value_raises(self):
        with self.assertRaises(ValueError):
            dominates({"acc": "high"}, {"acc": 1}, [("acc", "max")])

    # {"責務":"bool を数値として扱わないことを検証する","処理":["値が True の点を渡す","ValueError が出ることを確認する"],"引数":{},"戻り値":"なし","エラー":"アサーション失敗時に例外"}
    def test_bool_value_is_rejected(self):
        with self.assertRaises(ValueError):
            within_budget([{"cost": True}], {"cost": 1})


if __name__ == "__main__":
    unittest.main()
