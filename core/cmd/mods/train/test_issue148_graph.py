"""issue148_graph の単体試験（Issue #148）。"""

import unittest

from issue148_graph import add_edge, from_cir, neighbors, to_cir, validate_graph


def sample_graph():
    # 試験で共通に使う小さなグラフです。
    return {
        "nodes": ["猫", "動物", "魚"],
        "edges": [["猫", "は一種", "動物"], ["魚", "は一種", "動物"], ["猫", "好物", "魚"]],
    }


class ValidateGraphTest(unittest.TestCase):
    # validate_graph の検査を確かめる試験です。

    def test_empty_graph_is_ok(self):
        # 空のグラフは問題なしです。
        self.assertEqual(validate_graph({"nodes": [], "edges": []}), [])

    def test_sample_graph_is_ok(self):
        # 正しいグラフは問題なしです。
        self.assertEqual(validate_graph(sample_graph()), [])

    def test_non_dict_reports_problem(self):
        # 辞書でない入力は1件の問題として報告されます。
        problems = validate_graph(["猫"])
        self.assertEqual(len(problems), 1)
        self.assertIn("辞書", problems[0])

    def test_nodes_not_list_reported(self):
        # nodes がリストでない時は報告されます。
        problems = validate_graph({"nodes": "猫", "edges": []})
        self.assertTrue(any("nodes" in p for p in problems))

    def test_edges_not_list_reported(self):
        # edges がリストでない時は報告されます。
        problems = validate_graph({"nodes": [], "edges": None})
        self.assertTrue(any("edges" in p for p in problems))

    def test_duplicate_node_reported_once(self):
        # 同じノードが2回あれば、重複として1回だけ報告されます。
        problems = validate_graph({"nodes": ["猫", "猫", "猫"], "edges": []})
        self.assertEqual(len(problems), 1)
        self.assertIn("重複", problems[0])

    def test_missing_endpoint_reported(self):
        # 辺の端点がノードに無い時は報告されます。
        g = {"nodes": ["猫"], "edges": [["猫", "は一種", "犬"]]}
        problems = validate_graph(g)
        self.assertEqual(len(problems), 1)
        self.assertIn("犬", problems[0])

    def test_empty_label_reported(self):
        # 空のラベルは報告されます。
        g = {"nodes": ["猫", "動物"], "edges": [["猫", "", "動物"]]}
        problems = validate_graph(g)
        self.assertTrue(any("ラベル" in p for p in problems))

    def test_non_string_label_reported(self):
        # 文字列でないラベルは報告されます。
        g = {"nodes": ["猫", "動物"], "edges": [["猫", 3, "動物"]]}
        problems = validate_graph(g)
        self.assertTrue(any("ラベル" in p for p in problems))

    def test_edge_with_wrong_length_reported(self):
        # 3要素でない辺は報告されます。
        g = {"nodes": ["猫"], "edges": [["猫", "は一種"]]}
        problems = validate_graph(g)
        self.assertTrue(any("3要素" in p for p in problems))

    def test_unhashable_endpoint_does_not_raise(self):
        # 端点がリストなど扱えない値でも、例外にならず報告されます。
        g = {"nodes": ["猫"], "edges": [[["猫"], "は一種", "猫"]]}
        problems = validate_graph(g)
        self.assertTrue(len(problems) >= 1)


class AddEdgeTest(unittest.TestCase):
    # add_edge の追加と不変性を確かめる試験です。

    def test_add_edge_does_not_mutate_input(self):
        # 元のグラフは変わらず、新しい辞書が返されます。
        g = sample_graph()
        before = repr(g)
        new_g = add_edge(g, "魚", "は一種", "生物")
        self.assertEqual(repr(g), before)
        self.assertIsNot(new_g, g)
        self.assertIn(["魚", "は一種", "生物"], new_g["edges"])
        self.assertNotIn(["魚", "は一種", "生物"], g["edges"])

    def test_add_edge_adds_missing_nodes(self):
        # 足りない始点と終点はノードとして追加されます。
        new_g = add_edge({"nodes": [], "edges": []}, "猫", "は一種", "動物")
        self.assertEqual(new_g["nodes"], ["猫", "動物"])

    def test_add_edge_keeps_existing_nodes_unique(self):
        # 既にあるノードは重複して追加されません。
        new_g = add_edge(sample_graph(), "猫", "好物", "動物")
        self.assertEqual(new_g["nodes"].count("猫"), 1)
        self.assertEqual(new_g["nodes"].count("動物"), 1)

    def test_add_edge_empty_src_raises(self):
        # 始点が空文字なら ValueError になります。
        with self.assertRaises(ValueError) as cm:
            add_edge({"nodes": [], "edges": []}, "", "は一種", "動物")
        self.assertIn("始点", str(cm.exception))

    def test_add_edge_empty_label_raises(self):
        # ラベルが空文字なら ValueError になります。
        with self.assertRaises(ValueError) as cm:
            add_edge({"nodes": [], "edges": []}, "猫", "", "動物")
        self.assertIn("ラベル", str(cm.exception))

    def test_add_edge_non_string_dst_raises(self):
        # 終点が文字列でなければ ValueError になります。
        with self.assertRaises(ValueError):
            add_edge({"nodes": [], "edges": []}, "猫", "は一種", None)


class NeighborsTest(unittest.TestCase):
    # neighbors の隣接の取り出しを確かめる試験です。

    def test_neighbors_without_label_in_edge_order(self):
        # ラベル指定なしでは、辺の順に全ての終点が返ります。
        self.assertEqual(neighbors(sample_graph(), "猫"), ["動物", "魚"])

    def test_neighbors_with_label_filter(self):
        # ラベル指定があると、そのラベルの辺だけが対象になります。
        self.assertEqual(neighbors(sample_graph(), "猫", label="好物"), ["魚"])
        self.assertEqual(neighbors(sample_graph(), "猫", label="は一種"), ["動物"])

    def test_neighbors_no_duplicates(self):
        # 同じ終点への辺が複数あっても、終点は1回だけ返ります。
        g = {"nodes": ["猫", "動物"], "edges": [["猫", "は一種", "動物"], ["猫", "は一種", "動物"]]}
        self.assertEqual(neighbors(g, "猫"), ["動物"])

    def test_neighbors_unknown_node_is_empty(self):
        # 辺が無いノードでは空リストになります。
        self.assertEqual(neighbors(sample_graph(), "犬"), [])

    def test_neighbors_invalid_graph_raises(self):
        # 不正なグラフでは ValueError になります。
        with self.assertRaises(ValueError):
            neighbors({"nodes": [], "edges": [["猫", "は一種", "動物"]]}, "猫")


class CirTest(unittest.TestCase):
    # to_cir と from_cir の変換を確かめる試験です。

    def test_to_cir_is_sorted_lines(self):
        # 行は「始点 ラベル 終点」で、辞書順に並びます。
        lines = to_cir(sample_graph())
        self.assertEqual(lines, sorted(lines))
        self.assertEqual(lines, ["猫 は一種 動物", "猫 好物 魚", "魚 は一種 動物"])

    def test_to_cir_empty_graph(self):
        # 辺の無いグラフは空のリストになります。
        self.assertEqual(to_cir({"nodes": ["猫"], "edges": []}), [])

    def test_to_cir_invalid_graph_raises(self):
        # 不正なグラフは ValueError になります。
        with self.assertRaises(ValueError):
            to_cir({"nodes": ["猫"], "edges": [["猫", "は一種", "犬"]]})

    def test_to_cir_rejects_space_in_name(self):
        # 空白を含む名前は CIR で表せないため ValueError になります。
        g = {"nodes": ["大きな 猫", "動物"], "edges": [["大きな 猫", "は一種", "動物"]]}
        with self.assertRaises(ValueError):
            to_cir(g)

    def test_round_trip_to_cir_from_cir(self):
        # CIR から戻したグラフを再び CIR にすると、同じ行になります。
        lines = to_cir(sample_graph())
        self.assertEqual(to_cir(from_cir(lines)), lines)

    def test_round_trip_from_cir_to_cir_graph(self):
        # 辺の集合は、変換の往復で同じになります（順序は辞書順）。
        g = from_cir(["猫 は一種 動物", "魚 は一種 動物"])
        self.assertEqual(sorted(g["edges"]), [["猫", "は一種", "動物"], ["魚", "は一種", "動物"]])

    def test_from_cir_nodes_sorted_unique(self):
        # from_cir のノードは辞書順で重複なしです。
        g = from_cir(["猫 は一種 動物", "魚 は一種 動物", "猫 好物 魚"])
        self.assertEqual(g["nodes"], ["動物", "猫", "魚"])

    def test_from_cir_empty_list(self):
        # 行が無ければ空のグラフになります。
        self.assertEqual(from_cir([]), {"nodes": [], "edges": []})

    def test_from_cir_two_fields_raises(self):
        # 項目が2個しかない行は ValueError になります。
        with self.assertRaises(ValueError) as cm:
            from_cir(["猫 動物"])
        self.assertIn("1行目", str(cm.exception))

    def test_from_cir_four_fields_raises(self):
        # 項目が4個ある行は ValueError になります。
        with self.assertRaises(ValueError):
            from_cir(["猫 は 一種 動物"])

    def test_from_cir_double_space_raises(self):
        # 空白が連続して空の項目が生じる行は ValueError になります。
        with self.assertRaises(ValueError):
            from_cir(["猫  動物"])

    def test_isolated_node_is_not_in_cir(self):
        # CIR は辺だけを表すため、辺の無いノードは行にも戻りのノードにも残りません。
        g = {"nodes": ["猫", "動物", "孤立"], "edges": [["猫", "は一種", "動物"]]}
        lines = to_cir(g)
        self.assertEqual(lines, ["猫 は一種 動物"])
        self.assertNotIn("孤立", from_cir(lines)["nodes"])


if __name__ == "__main__":
    unittest.main()
