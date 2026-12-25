"""issue157_tsn_ref の試験。"""

import unittest

from issue157_tsn_ref import accuracy_gain, compare_runs, cost_per_gain, plan_small_ref


class CompareRunsTest(unittest.TestCase):
    # 最もスコアの高い実行が best になることを確認する
    def test_best_is_highest_score(self):
        result = compare_runs([{"name": "a", "score": 0.5}, {"name": "b", "score": 0.9}])
        self.assertEqual(result["best"], "b")

    # ranking がスコアの降順になることを確認する
    def test_ranking_is_descending(self):
        result = compare_runs([{"name": "a", "score": 1.0}, {"name": "b", "score": 3.0}, {"name": "c", "score": 2.0}])
        self.assertEqual(result["ranking"], ["b", "c", "a"])

    # 同点のときは名前の昇順になることを確認する
    def test_ties_broken_by_name(self):
        result = compare_runs([{"name": "z", "score": 1.0}, {"name": "m", "score": 1.0}])
        self.assertEqual(result["ranking"], ["m", "z"])
        self.assertEqual(result["best"], "m")

    # 1件だけの場合にその実行が best になることを確認する
    def test_single_run(self):
        result = compare_runs([{"name": "only", "score": -2.5}])
        self.assertEqual(result, {"best": "only", "ranking": ["only"]})

    # 空のリストで ValueError になることを確認する
    def test_empty_list_raises(self):
        with self.assertRaises(ValueError):
            compare_runs([])

    # リスト以外の入力で ValueError になることを確認する
    def test_non_list_raises(self):
        with self.assertRaises(ValueError):
            compare_runs("abc")

    # 要素が辞書でない場合に ValueError になることを確認する
    def test_non_dict_item_raises(self):
        with self.assertRaises(ValueError):
            compare_runs([("a", 1.0)])

    # name が文字列でない場合に ValueError になることを確認する
    def test_non_str_name_raises(self):
        with self.assertRaises(ValueError):
            compare_runs([{"name": 1, "score": 1.0}])

    # score が無限大の場合に ValueError になることを確認する
    def test_infinite_score_raises(self):
        with self.assertRaises(ValueError):
            compare_runs([{"name": "a", "score": float("inf")}])

    # score が NaN の場合に ValueError になることを確認する
    def test_nan_score_raises(self):
        with self.assertRaises(ValueError):
            compare_runs([{"name": "a", "score": float("nan")}])

    # score が bool の場合に ValueError になることを確認する
    def test_bool_score_raises(self):
        with self.assertRaises(ValueError):
            compare_runs([{"name": "a", "score": True}])


class AccuracyGainTest(unittest.TestCase):
    # 改善量が候補から基準を引いた値になることを確認する
    def test_positive_gain(self):
        self.assertEqual(accuracy_gain(0.5, 0.75), 0.25)

    # 改善量が負になる場合も正しく求めることを確認する
    def test_negative_gain(self):
        self.assertEqual(accuracy_gain(0.9, 0.6), -0.3)

    # 小数点以下4桁に丸められることを確認する
    def test_rounded_to_four_decimals(self):
        self.assertEqual(accuracy_gain(0.0, 1.0 / 3.0), 0.3333)

    # 範囲外の値で ValueError になることを確認する
    def test_out_of_range_raises(self):
        with self.assertRaises(ValueError):
            accuracy_gain(-0.1, 0.5)
        with self.assertRaises(ValueError):
            accuracy_gain(0.5, 1.2)

    # 数値でない値で ValueError になることを確認する
    def test_non_number_raises(self):
        with self.assertRaises(ValueError):
            accuracy_gain("0.1", 0.5)


class CostPerGainTest(unittest.TestCase):
    # 改善量が正のとき秒数を改善量で割った値になることを確認する
    def test_positive_gain(self):
        self.assertEqual(cost_per_gain(0.5, 10.0), 20.0)

    # 改善量が0のとき None になることを確認する
    def test_zero_gain_returns_none(self):
        self.assertIsNone(cost_per_gain(0.0, 10.0))

    # 改善量が負のとき None になることを確認する
    def test_negative_gain_returns_none(self):
        self.assertIsNone(cost_per_gain(-0.1, 10.0))

    # 秒数が負のとき ValueError になることを確認する
    def test_negative_seconds_raises(self):
        with self.assertRaises(ValueError):
            cost_per_gain(0.1, -1.0)


class PlanSmallRefTest(unittest.TestCase):
    # 予算が層数で割り切れる場合の結果を確認する
    def test_even_split(self):
        self.assertEqual(plan_small_ref(12, 4), {"per_layer": 3, "total": 12})

    # 端数が切り捨てられ、合計が予算以下になることを確認する
    def test_floor_split(self):
        self.assertEqual(plan_small_ref(10, 3), {"per_layer": 3, "total": 9})

    # 予算と層数が同じ場合に1層あたり1になることを確認する
    def test_budget_equals_layers(self):
        self.assertEqual(plan_small_ref(5, 5), {"per_layer": 1, "total": 5})

    # 層数が0以下の場合に ValueError になることを確認する
    def test_zero_layers_raises(self):
        with self.assertRaises(ValueError):
            plan_small_ref(10, 0)

    # 予算が層数より少ない場合に ValueError になることを確認する
    def test_budget_below_layers_raises(self):
        with self.assertRaises(ValueError):
            plan_small_ref(2, 3)

    # 予算が整数でない場合に ValueError になることを確認する
    def test_non_int_budget_raises(self):
        with self.assertRaises(ValueError):
            plan_small_ref(10.0, 2)


if __name__ == "__main__":
    unittest.main()
