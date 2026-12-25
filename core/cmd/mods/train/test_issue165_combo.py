#!/usr/bin/env python3
# issue165_combo の試験。組み合わせ・実行 id・並べ替え・上位選択と不正入力の拒否を確かめる。ファイル入出力は行わない。
# {"責務":{"TestIssue165Combo":"組み合わせ探索の純粋関数を unittest で確かめる"},"処理":["grid の順番と件数を確かめる","run_id の安定性と不正入力を確かめる","reproducible_order の再現性を確かめる","select_top の並びと不正入力を確かめる"],"引数":{},"戻り値":{},"副作用":{"なし":"入出力を行わない"}}

import math
import unittest

from issue165_combo import grid, reproducible_order, run_id, select_top


# {"責務":{"TestIssue165Combo":"issue165_combo の振る舞いを試験するテストケースの集まり"},"処理":["grid の順番・件数・誤りを確かめる","run_id の形式と誤りを確かめる","reproducible_order の再現性を確かめる","select_top の上位選択と誤りを確かめる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":["同じ入力から同じ結果が出ることを重視する"]}
class TestIssue165Combo(unittest.TestCase):

    # {"責務":{"test_grid_order_is_lexicographic_by_name":"名前の昇順の辞書順で組み合わせが並ぶことを確かめる"},"処理":["名前を逆順に与えて並びを比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_grid_order_is_lexicographic_by_name(self):
        got = grid({"b": [1, 2], "a": ["x", "y"]})
        self.assertEqual(
            got,
            [
                {"a": "x", "b": 1},
                {"a": "x", "b": 2},
                {"a": "y", "b": 1},
                {"a": "y", "b": 2},
            ],
        )

    # {"責務":{"test_grid_count_is_product":"組み合わせの件数が各選択肢の数の積になることを確かめる"},"処理":["三つの選択肢で件数を数える"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_grid_count_is_product(self):
        got = grid({"op": [1, 2, 3], "method": ["a", "b"], "lr": [0.1]})
        self.assertEqual(len(got), 6)

    # {"責務":{"test_grid_single_option":"選択肢が一つの時に値の数だけ組み合わせができることを確かめる"},"処理":["一つの選択肢で件数と中身を確かめる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_grid_single_option(self):
        self.assertEqual(grid({"only": ["p", "q"]}), [{"only": "p"}, {"only": "q"}])

    # {"責務":{"test_grid_returns_fresh_dicts":"返された辞書を書き換えても別の組み合わせに影響しないことを確かめる"},"処理":["一つ目の辞書を書き換えて二つ目を確かめる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_grid_returns_fresh_dicts(self):
        got = grid({"a": [1, 2]})
        got[0]["a"] = 99
        self.assertEqual(got[1], {"a": 2})

    # {"責務":{"test_grid_rejects_empty_dict":"空の辞書を ValueError で拒否することを確かめる"},"処理":["空の辞書を渡す"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_grid_rejects_empty_dict(self):
        with self.assertRaises(ValueError):
            grid({})

    # {"責務":{"test_grid_rejects_non_dict":"辞書でない入力を ValueError で拒否することを確かめる"},"処理":["リストと None を渡す"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_grid_rejects_non_dict(self):
        with self.assertRaises(ValueError):
            grid([("a", [1])])
        with self.assertRaises(ValueError):
            grid(None)

    # {"責務":{"test_grid_rejects_empty_value_list":"空の選択肢リストを ValueError で拒否することを確かめる"},"処理":["値が空リストの選択肢を渡す"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_grid_rejects_empty_value_list(self):
        with self.assertRaises(ValueError):
            grid({"a": [1], "b": []})

    # {"責務":{"test_grid_rejects_non_list_value":"リストでない選択肢の値を ValueError で拒否することを確かめる"},"処理":["値が整数の選択肢を渡す"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_grid_rejects_non_list_value(self):
        with self.assertRaises(ValueError):
            grid({"a": 3})

    # {"責務":{"test_run_id_format":"実行 id が key=value を昇順に & で連結し seed を付けることを確かめる"},"処理":["二つの項目と seed で文字列を比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_run_id_format(self):
        self.assertEqual(run_id({"b": 2, "a": "x"}, 7), "a=x&b=2#seed=7")

    # {"責務":{"test_run_id_empty_config":"空の設定でも seed だけの実行 id ができることを確かめる"},"処理":["空の設定で文字列を比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_run_id_empty_config(self):
        self.assertEqual(run_id({}, 0), "#seed=0")

    # {"責務":{"test_run_id_is_stable":"同じ入力から同じ実行 id が出ることを確かめる"},"処理":["同じ入力を二回渡して比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_run_id_is_stable(self):
        config = {"op": "add", "method": "lora"}
        self.assertEqual(run_id(config, 3), run_id(dict(config), 3))

    # {"責務":{"test_run_id_depends_on_seed":"seed が違えば実行 id も違うことを確かめる"},"処理":["seed の違う二つの id を比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_run_id_depends_on_seed(self):
        self.assertNotEqual(run_id({"a": 1}, 0), run_id({"a": 1}, 1))

    # {"責務":{"test_run_id_rejects_bool_seed":"bool の seed を ValueError で拒否することを確かめる"},"処理":["True と False を seed に渡す"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_run_id_rejects_bool_seed(self):
        with self.assertRaises(ValueError):
            run_id({}, True)
        with self.assertRaises(ValueError):
            run_id({}, False)

    # {"責務":{"test_run_id_rejects_negative_seed":"負の seed を ValueError で拒否することを確かめる"},"処理":["-1 を seed に渡す"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_run_id_rejects_negative_seed(self):
        with self.assertRaises(ValueError):
            run_id({}, -1)

    # {"責務":{"test_run_id_rejects_bad_config":"辞書でない設定を ValueError で拒否することを確かめる"},"処理":["リストを設定に渡す"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_run_id_rejects_bad_config(self):
        with self.assertRaises(ValueError):
            run_id([("a", 1)], 0)

    # {"責務":{"test_reproducible_order_same_seed_same_result":"同じ seed から同じ順番が出ることを確かめる"},"処理":["同じ seed で二回並べ替えて比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_reproducible_order_same_seed_same_result(self):
        configs = [{"i": i} for i in range(10)]
        self.assertEqual(reproducible_order(configs, 5), reproducible_order(configs, 5))

    # {"責務":{"test_reproducible_order_keeps_input":"並べ替えで元のリストが変わらないことを確かめる"},"処理":["元の並びを複写して比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_reproducible_order_keeps_input(self):
        configs = [{"i": 0}, {"i": 1}, {"i": 2}]
        before = list(configs)
        reproducible_order(configs, 1)
        self.assertEqual(configs, before)

    # {"責務":{"test_reproducible_order_is_permutation":"並べ替えの結果が元と同じ要素の並びであることを確かめる"},"処理":["要素の集合を比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_reproducible_order_is_permutation(self):
        configs = [{"i": i} for i in range(6)]
        got = reproducible_order(configs, 42)
        self.assertEqual(sorted(c["i"] for c in got), list(range(6)))

    # {"責務":{"test_reproducible_order_rejects_bad_seed":"不正な seed を ValueError で拒否することを確かめる"},"処理":["負の seed と bool の seed を渡す"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_reproducible_order_rejects_bad_seed(self):
        with self.assertRaises(ValueError):
            reproducible_order([], -2)
        with self.assertRaises(ValueError):
            reproducible_order([], True)

    # {"責務":{"test_select_top_max":"max で大きいスコアの順に上位を選ぶことを確かめる"},"処理":["三件から上位二件を選ぶ"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_select_top_max(self):
        results = [
            {"config": {"a": 1}, "score": 0.5},
            {"config": {"a": 2}, "score": 0.9},
            {"config": {"a": 3}, "score": 0.1},
        ]
        top = select_top(results, 2, "max")
        self.assertEqual([r["config"]["a"] for r in top], [2, 1])

    # {"責務":{"test_select_top_min":"min で小さいスコアの順に上位を選ぶことを確かめる"},"処理":["三件から下位側の上位一件を選ぶ"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_select_top_min(self):
        results = [
            {"config": {"a": 1}, "score": 0.5},
            {"config": {"a": 2}, "score": 0.9},
            {"config": {"a": 3}, "score": 0.1},
        ]
        top = select_top(results, 1, "min")
        self.assertEqual(top[0]["config"], {"a": 3})

    # {"責務":{"test_select_top_ties_by_run_id":"同点の時は実行 id の順に並ぶことを確かめる"},"処理":["同じスコアの二件を逆順で渡して並びを比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_select_top_ties_by_run_id(self):
        results = [
            {"config": {"a": "z"}, "score": 1.0},
            {"config": {"a": "b"}, "score": 1.0},
        ]
        top = select_top(results, 2, "max")
        self.assertEqual([r["config"]["a"] for r in top], ["b", "z"])

    # {"責務":{"test_select_top_k_larger_than_results":"k が件数より大きい時は全件を返すことを確かめる"},"処理":["二件で k=5 を渡す"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_select_top_k_larger_than_results(self):
        results = [{"config": {"a": 1}, "score": 1.0}, {"config": {"a": 2}, "score": 2.0}]
        self.assertEqual(len(select_top(results, 5, "max")), 2)

    # {"責務":{"test_select_top_empty_results":"結果が空なら空のリストを返すことを確かめる"},"処理":["空の並びを渡す"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_select_top_empty_results(self):
        self.assertEqual(select_top([], 3, "min"), [])

    # {"責務":{"test_select_top_rejects_bad_k":"k が 1 未満・bool・小数の時に ValueError を出すことを確かめる"},"処理":["0・True・1.5 を k に渡す"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_select_top_rejects_bad_k(self):
        results = [{"config": {}, "score": 1.0}]
        for bad in (0, True, 1.5):
            with self.assertRaises(ValueError):
                select_top(results, bad, "max")

    # {"責務":{"test_select_top_rejects_bad_direction":"方向が max・min 以外の時に ValueError を出すことを確かめる"},"処理":["up という方向を渡す"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_select_top_rejects_bad_direction(self):
        with self.assertRaises(ValueError):
            select_top([], 1, "up")

    # {"責務":{"test_select_top_rejects_non_finite_score":"NaN・無限大・bool のスコアを ValueError で拒否することを確かめる"},"処理":["不正なスコアを一件ずつ渡す"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_select_top_rejects_non_finite_score(self):
        for bad in (math.nan, math.inf, -math.inf, True, "1.0"):
            with self.assertRaises(ValueError):
                select_top([{"config": {}, "score": bad}], 1, "max")

    # {"責務":{"test_select_top_rejects_missing_fields":"config か score が無い結果を ValueError で拒否することを確かめる"},"処理":["score の無い辞書を渡す"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_select_top_rejects_missing_fields(self):
        with self.assertRaises(ValueError):
            select_top([{"config": {}}], 1, "max")

    # {"責務":{"test_select_top_does_not_change_input":"選択で元の結果の並びが変わらないことを確かめる"},"処理":["元の並びの先頭を記録し、選択後に比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_select_top_does_not_change_input(self):
        results = [{"config": {"a": 1}, "score": 0.1}, {"config": {"a": 2}, "score": 0.2}]
        first = results[0]
        select_top(results, 1, "max")
        self.assertIs(results[0], first)


if __name__ == "__main__":
    unittest.main()
