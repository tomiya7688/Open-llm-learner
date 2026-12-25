"""issue150_propagate の試験。"""

import unittest

from issue150_propagate import propagate, recomputed_count, topo_order


# 上流の値の合計を返す関数（試験用）
def _sum_fn(node, up_values):
    return sum(up_values.values())


# 呼び出し回数を数える関数を作る（試験用）
def _counting_fn(calls):
    def fn(node, up_values):
        calls.append(node)
        return sum(up_values.values())
    return fn


# 連鎖 a -> b -> c のネットワーク（試験用）
CHAIN = {"deps": {"a": [], "b": ["a"], "c": ["b"]}}
# ダイヤモンド a -> b, a -> c, (b, c) -> d のネットワーク（試験用）
DIAMOND = {"deps": {"a": [], "b": ["a"], "c": ["a"], "d": ["b", "c"]}}


class TopoOrderTest(unittest.TestCase):
    def test_chain_order(self):
        # 連鎖は上流から順に並ぶ
        self.assertEqual(topo_order(CHAIN), ["a", "b", "c"])

    def test_contains_all_nodes(self):
        # 全ノードが1回ずつ含まれる
        order = topo_order(DIAMOND)
        self.assertEqual(sorted(order), ["a", "b", "c", "d"])

    def test_dependencies_come_first(self):
        # どのノードも、その上流より後ろに並ぶ
        order = topo_order(DIAMOND)
        pos = {node: i for i, node in enumerate(order)}
        for node, ups in DIAMOND["deps"].items():
            for up in ups:
                self.assertLess(pos[up], pos[node])

    def test_deterministic_for_roots(self):
        # 入次数0のノードはノード名の順に並ぶ
        net = {"deps": {"z": [], "m": [], "a": []}}
        self.assertEqual(topo_order(net), ["a", "m", "z"])

    def test_empty_network(self):
        # ノードが無ければ空のリストを返す
        self.assertEqual(topo_order({"deps": {}}), [])

    def test_cycle_raises(self):
        # 循環があれば ValueError
        net = {"deps": {"a": ["b"], "b": ["a"]}}
        with self.assertRaises(ValueError):
            topo_order(net)

    def test_self_loop_raises(self):
        # 自己ループも循環として扱う
        net = {"deps": {"a": ["a"]}}
        with self.assertRaises(ValueError):
            topo_order(net)

    def test_unknown_upstream_raises(self):
        # 存在しない上流を参照すると ValueError
        net = {"deps": {"a": ["zz"]}}
        with self.assertRaises(ValueError):
            topo_order(net)

    def test_missing_deps_key_raises(self):
        # deps キーが無ければ ValueError
        with self.assertRaises(ValueError):
            topo_order({"nodes": {}})

    def test_non_dict_network_raises(self):
        # 辞書以外は TypeError
        with self.assertRaises(TypeError):
            topo_order(["a"])


class PropagateTest(unittest.TestCase):
    def test_downstream_only_updated(self):
        # 変化したノードの下流だけが更新される
        values = {"a": 5, "b": 1, "c": 1}
        result = propagate(CHAIN, values, ["a"], _sum_fn)
        self.assertEqual(result, {"a": 5, "b": 5, "c": 5})

    def test_unrelated_node_unchanged(self):
        # 関係の無いノードは値が変わらない
        net = {"deps": {"a": [], "b": ["a"], "x": []}}
        values = {"a": 1, "b": 0, "x": 99}
        result = propagate(net, values, ["a"], _sum_fn)
        self.assertEqual(result["x"], 99)
        self.assertEqual(result["b"], 1)

    def test_input_values_not_mutated(self):
        # 元の values 辞書は変更されない
        values = {"a": 2, "b": 0, "c": 0}
        propagate(CHAIN, values, ["a"], _sum_fn)
        self.assertEqual(values, {"a": 2, "b": 0, "c": 0})

    def test_no_change_no_recompute(self):
        # 変化が無ければ fn は1度も呼ばれない
        calls = []
        values = {"a": 1, "b": 1, "c": 1}
        result = propagate(CHAIN, values, [], _counting_fn(calls))
        self.assertEqual(calls, [])
        self.assertEqual(result, values)

    def test_diamond_recomputed_once(self):
        # ダイヤモンドの合流点 d は1回だけ再計算される
        calls = []
        values = {"a": 1, "b": 0, "c": 0, "d": 0}
        propagate(DIAMOND, values, ["a"], _counting_fn(calls))
        self.assertEqual(calls.count("d"), 1)

    def test_diamond_values(self):
        # ダイヤモンドで正しい値が求まる
        values = {"a": 3, "b": 0, "c": 0, "d": 0}
        result = propagate(DIAMOND, values, ["a"], _sum_fn)
        self.assertEqual(result["b"], 3)
        self.assertEqual(result["c"], 3)
        self.assertEqual(result["d"], 6)

    def test_changed_node_not_recomputed(self):
        # 変化したノード自身は fn で再計算されない
        calls = []
        net = {"deps": {"a": [], "b": ["a"]}}
        values = {"a": 7, "b": 0}
        result = propagate(net, values, ["a"], _counting_fn(calls))
        self.assertNotIn("a", calls)
        self.assertEqual(result["a"], 7)

    def test_only_downstream_called(self):
        # fn が呼ばれるのは下流ノードだけ
        calls = []
        net = {"deps": {"a": [], "b": ["a"], "x": [], "y": ["x"]}}
        values = {"a": 1, "b": 0, "x": 0, "y": 0}
        propagate(net, values, ["a"], _counting_fn(calls))
        self.assertEqual(calls, ["b"])

    def test_fn_receives_upstream_dict(self):
        # fn には上流ノードの値の辞書が渡される
        seen = {}

        def fn(node, up_values):
            seen[node] = dict(up_values)
            return 0

        values = {"a": 1, "b": 2, "c": 0, "d": 0}
        propagate(DIAMOND, values, ["a"], fn)
        # b と c は先に再計算されて 0 になるため、d にはその値が渡る
        self.assertEqual(seen["d"], {"b": 0, "c": 0})

    def test_missing_upstream_value_raises(self):
        # 変化していない上流の値が無ければ ValueError
        net = {"deps": {"a": [], "b": ["a"]}}
        with self.assertRaises(ValueError):
            propagate(net, {}, ["a"], _sum_fn)

    def test_unknown_changed_raises(self):
        # 未知の変化ノードは ValueError
        values = {"a": 1, "b": 0, "c": 0}
        with self.assertRaises(ValueError):
            propagate(CHAIN, values, ["zz"], _sum_fn)

    def test_changed_not_list_raises(self):
        # changed がリストでなければ TypeError
        values = {"a": 1, "b": 0, "c": 0}
        with self.assertRaises(TypeError):
            propagate(CHAIN, values, "a", _sum_fn)

    def test_fn_not_callable_raises(self):
        # fn が関数でなければ TypeError
        values = {"a": 1, "b": 0, "c": 0}
        with self.assertRaises(TypeError):
            propagate(CHAIN, values, ["a"], 3)

    def test_values_not_dict_raises(self):
        # values が辞書でなければ TypeError
        with self.assertRaises(TypeError):
            propagate(CHAIN, [1, 2, 3], ["a"], _sum_fn)

    def test_cycle_network_raises(self):
        # 循環のあるネットワークは ValueError
        net = {"deps": {"a": ["b"], "b": ["a"]}}
        with self.assertRaises(ValueError):
            propagate(net, {"a": 0, "b": 0}, ["a"], _sum_fn)


class RecomputedCountTest(unittest.TestCase):
    def test_chain_count(self):
        # a が変わると b と c の2つが再計算対象
        self.assertEqual(recomputed_count(CHAIN, ["a"]), 2)

    def test_changed_nodes_excluded(self):
        # 変化したノード自身は数えない
        self.assertEqual(recomputed_count(CHAIN, ["a", "b"]), 1)

    def test_diamond_counted_once(self):
        # ダイヤモンドの合流点は1回だけ数える
        self.assertEqual(recomputed_count(DIAMOND, ["a"]), 3)

    def test_no_change_zero(self):
        # 変化が無ければ 0
        self.assertEqual(recomputed_count(DIAMOND, []), 0)

    def test_matches_fn_calls(self):
        # 数えた値は propagate の fn 呼び出し回数と一致する
        calls = []
        values = {"a": 1, "b": 0, "c": 0, "d": 0}
        propagate(DIAMOND, values, ["a"], _counting_fn(calls))
        self.assertEqual(recomputed_count(DIAMOND, ["a"]), len(calls))

    def test_unrelated_excluded(self):
        # 関係の無いノードは数えない
        net = {"deps": {"a": [], "b": ["a"], "x": [], "y": ["x"]}}
        self.assertEqual(recomputed_count(net, ["a"]), 1)

    def test_unknown_changed_raises(self):
        # 未知の変化ノードは ValueError
        with self.assertRaises(ValueError):
            recomputed_count(CHAIN, ["zz"])


if __name__ == "__main__":
    unittest.main()
