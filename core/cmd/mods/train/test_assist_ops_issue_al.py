# assist_ops_issue_al の操作の入口（OPS・型検査・キー検査・結果の形）を確かめる試験
import unittest

from assist_ops_issue_al import OPS, run_flow_order, run_preset_expand


class OpsTableTest(unittest.TestCase):
    # 対応表に二つの操作名が登録されていること
    def test_ops_has_both_names(self):
        self.assertEqual(set(OPS), {"utility_preset_expand", "utility_flow_order"})

    # 対応表の関数が入口の関数を指すこと
    def test_ops_points_to_entry_functions(self):
        self.assertIs(OPS["utility_preset_expand"], run_preset_expand)
        self.assertIs(OPS["utility_flow_order"], run_flow_order)


class RunPresetExpandTest(unittest.TestCase):
    # 正しいプリセットを展開し、expanded キーに結果を入れて返すこと
    def test_returns_expanded_result(self):
        params = {
            "preset": {
                "name": "例",
                "agents": [{"id": "a1", "role": "役割"}],
                "files": [{"path": "z.txt", "from": "x"}, {"path": "b.txt", "from": "y"}],
            }
        }
        result = run_preset_expand(params)
        self.assertEqual(result, {"expanded": {"project_files": ["b.txt", "z.txt"], "agents": ["a1"]}})

    # params が dict でなければ TypeError になること
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run_preset_expand(["preset"])

    # preset キーが無ければ日本語の ValueError になること
    def test_missing_preset_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            run_preset_expand({})
        self.assertIn("preset", str(ctx.exception))

    # 問題のあるプリセットは展開の ValueError をそのまま送ること
    def test_invalid_preset_propagates_value_error(self):
        params = {"preset": {"name": "x", "agents": [], "files": [{"path": "../a", "from": "b"}]}}
        with self.assertRaises(ValueError):
            run_preset_expand(params)


class RunFlowOrderTest(unittest.TestCase):
    # 二要素リストの辺から実行順を order キーで返すこと
    def test_returns_order(self):
        params = {"nodes": ["b", "a", "c"], "edges": [["a", "b"]]}
        self.assertEqual(run_flow_order(params), {"order": ["a", "b", "c"]})

    # 辺が空でも名前順の結果になること
    def test_empty_edges(self):
        self.assertEqual(run_flow_order({"nodes": ["y", "x"], "edges": []}), {"order": ["x", "y"]})

    # 辺が二要素のリストでなければ ValueError になること
    def test_edge_not_two_items_raises(self):
        with self.assertRaises(ValueError):
            run_flow_order({"nodes": ["a", "b"], "edges": [["a"]]})

    # edges がリストでなければ ValueError になること
    def test_edges_not_list_raises(self):
        with self.assertRaises(ValueError):
            run_flow_order({"nodes": ["a"], "edges": "a-b"})

    # nodes か edges が無ければ ValueError になること
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            run_flow_order({"nodes": ["a"]})
        self.assertIn("edges", str(ctx.exception))

    # params が dict でなければ TypeError になること
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run_flow_order("nodes")

    # 循環は topo_order の ValueError をそのまま送ること
    def test_cycle_propagates_value_error(self):
        with self.assertRaises(ValueError):
            run_flow_order({"nodes": ["a", "b"], "edges": [["a", "b"], ["b", "a"]]})


if __name__ == "__main__":
    unittest.main()
