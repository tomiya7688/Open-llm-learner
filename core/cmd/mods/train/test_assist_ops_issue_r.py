"""assist_ops_issue_r の単体試験（Issue #148）。"""

import unittest

from assist_ops_issue_r import OPS, run_graph_cir, run_graph_validate


GOOD_GRAPH = {
    "nodes": ["猫", "動物"],
    "edges": [["猫", "は一種", "動物"]],
}


class OpsTableTest(unittest.TestCase):
    # OPS の登録内容を確かめる試験です。

    def test_ops_keys(self):
        # 2つの操作名が登録されています。
        self.assertEqual(set(OPS), {"utility_graph_validate", "utility_graph_cir"})

    def test_ops_point_to_runners(self):
        # 操作名は対応する実行関数を指します。
        self.assertIs(OPS["utility_graph_validate"], run_graph_validate)
        self.assertIs(OPS["utility_graph_cir"], run_graph_cir)


class GraphValidateOpTest(unittest.TestCase):
    # utility_graph_validate の動作を確かめる試験です。

    def test_valid_graph_has_no_problems(self):
        # 正しいグラフでは problems が空です。
        self.assertEqual(run_graph_validate({"graph": GOOD_GRAPH}), {"problems": []})

    def test_invalid_graph_reports_problems(self):
        # 端点が不足したグラフでは問題が報告されます。
        bad = {"nodes": ["猫"], "edges": [["猫", "は一種", "動物"]]}
        result = run_graph_validate({"graph": bad})
        self.assertEqual(len(result["problems"]), 1)

    def test_missing_graph_key_raises_value_error(self):
        # graph キーが無いと ValueError になります。
        with self.assertRaises(ValueError) as cm:
            run_graph_validate({})
        self.assertIn("graph", str(cm.exception))

    def test_non_dict_params_raises_type_error(self):
        # params が辞書でなければ TypeError になります。
        with self.assertRaises(TypeError):
            run_graph_validate(["graph"])


class GraphCirOpTest(unittest.TestCase):
    # utility_graph_cir の動作を確かめる試験です。

    def test_cir_lines_returned(self):
        # グラフは CIR の行リストとして返ります。
        self.assertEqual(run_graph_cir({"graph": GOOD_GRAPH}), {"lines": ["猫 は一種 動物"]})

    def test_missing_graph_key_raises_value_error(self):
        # graph キーが無いと ValueError になります。
        with self.assertRaises(ValueError):
            run_graph_cir({"other": 1})

    def test_non_dict_params_raises_type_error(self):
        # params が辞書でなければ TypeError になります。
        with self.assertRaises(TypeError):
            run_graph_cir(None)

    def test_invalid_graph_raises_value_error(self):
        # 不正なグラフは ValueError になります。
        with self.assertRaises(ValueError):
            run_graph_cir({"graph": {"nodes": [], "edges": [["猫", "は一種", "動物"]]}})


if __name__ == "__main__":
    unittest.main()
