# comfy_workflow.check_workflow の試験。実行もサーバー接続もせず、静的な検査だけを確かめる。
import copy
import unittest

import comfy_workflow


def _node(class_type, inputs=None):
    # 試験用のノード定義を作る（inputs を省略すると空の辞書）
    return {"class_type": class_type, "inputs": {} if inputs is None else inputs}


class CheckWorkflowTest(unittest.TestCase):

    def test_empty_workflow_is_ok(self):
        # 空のワークフローは問題なし・順序は空
        result = comfy_workflow.check_workflow({})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["order"], [])

    def test_chain_gives_topological_order(self):
        # 1 -> 2 -> 3 の鎖は依存の順に並ぶ
        wf = {
            "1": _node("Load"),
            "2": _node("Filter", {"image": ["1", 0]}),
            "3": _node("Save", {"image": ["2", 0]}),
        }
        result = comfy_workflow.check_workflow(wf)
        self.assertTrue(result["ok"])
        self.assertEqual(result["order"], ["1", "2", "3"])

    def test_ties_are_sorted_by_id(self):
        # 依存の無いノードはIDの昇順に並ぶ
        wf = {"b": _node("B"), "a": _node("A"), "c": _node("C")}
        result = comfy_workflow.check_workflow(wf)
        self.assertEqual(result["order"], ["a", "b", "c"])

    def test_diamond_order_is_deterministic(self):
        # 菱形の依存でも、同順位の取り出しはIDの昇順になる
        wf = {
            "top": _node("Top"),
            "left": _node("L", {"x": ["top", 0]}),
            "right": _node("R", {"x": ["top", 1]}),
            "end": _node("E", {"a": ["left", 0], "b": ["right", 0]}),
        }
        result = comfy_workflow.check_workflow(wf)
        self.assertTrue(result["ok"])
        self.assertEqual(result["order"], ["top", "left", "right", "end"])

    def test_plain_values_are_not_links(self):
        # 2要素でない一覧や、ただの値は参照として扱わない
        wf = {"1": _node("X", {"a": [1, 2, 3], "b": 5, "c": "text", "d": [1]})}
        result = comfy_workflow.check_workflow(wf)
        self.assertTrue(result["ok"])
        self.assertEqual(result["order"], ["1"])

    def test_missing_class_type_is_problem(self):
        # class_type が無いノードは問題として報告する
        result = comfy_workflow.check_workflow({"1": {"inputs": {}}})
        self.assertFalse(result["ok"])
        self.assertTrue(any("class_type" in p for p in result["problems"]))

    def test_empty_class_type_is_problem(self):
        # 空の文字列や空白だけの class_type は問題とする
        for bad in ("", "   ", 3):
            with self.subTest(class_type=bad):
                result = comfy_workflow.check_workflow({"1": {"class_type": bad, "inputs": {}}})
                self.assertFalse(result["ok"])

    def test_missing_or_non_dict_inputs_is_problem(self):
        # inputs が無い、または辞書でない時は問題とする
        for bad in ({"class_type": "A"}, {"class_type": "A", "inputs": [1]}):
            with self.subTest(node=bad):
                result = comfy_workflow.check_workflow({"1": bad})
                self.assertFalse(result["ok"])
                self.assertTrue(any("inputs" in p for p in result["problems"]))

    def test_link_to_missing_node_is_problem(self):
        # 存在しないノードへのリンクは問題とする
        wf = {"1": _node("A", {"x": ["9", 0]})}
        result = comfy_workflow.check_workflow(wf)
        self.assertFalse(result["ok"])
        self.assertTrue(any("存在しないノード" in p for p in result["problems"]))

    def test_link_with_non_string_target_is_problem(self):
        # 参照先が文字列でないリンクは問題とする（辞書の鍵として扱わない）
        wf = {"1": _node("A", {"x": [1, 0]})}
        result = comfy_workflow.check_workflow(wf)
        self.assertFalse(result["ok"])

    def test_negative_index_is_problem(self):
        # 出力番号が負の時は問題とする
        wf = {"1": _node("A"), "2": _node("B", {"x": ["1", -1]})}
        result = comfy_workflow.check_workflow(wf)
        self.assertFalse(result["ok"])
        self.assertTrue(any("出力番号" in p for p in result["problems"]))

    def test_non_int_index_is_problem(self):
        # 出力番号が整数でない時（文字列・真偽値）は問題とする
        for bad in ("0", True, 0.0):
            with self.subTest(index=bad):
                wf = {"1": _node("A"), "2": _node("B", {"x": ["1", bad]})}
                result = comfy_workflow.check_workflow(wf)
                self.assertFalse(result["ok"])

    def test_self_loop_is_cycle(self):
        # 自分自身を参照するノードは循環とみなし、order を空にする
        wf = {"1": _node("A", {"x": ["1", 0]})}
        result = comfy_workflow.check_workflow(wf)
        self.assertFalse(result["ok"])
        self.assertEqual(result["order"], [])
        self.assertTrue(any("循環" in p for p in result["problems"]))

    def test_two_node_cycle_is_detected(self):
        # 2つのノードの相互参照も循環として検出する
        wf = {
            "a": _node("A", {"x": ["b", 0]}),
            "b": _node("B", {"x": ["a", 0]}),
            "c": _node("C"),
        }
        result = comfy_workflow.check_workflow(wf)
        self.assertFalse(result["ok"])
        self.assertEqual(result["order"], [])

    def test_multiple_problems_are_all_reported(self):
        # 問題が複数あれば、すべて problems に入る
        wf = {
            "1": {"inputs": {}},
            "2": _node("B", {"x": ["9", 0]}),
            "3": _node("C", {"x": ["2", -2]}),
        }
        result = comfy_workflow.check_workflow(wf)
        self.assertFalse(result["ok"])
        self.assertGreaterEqual(len(result["problems"]), 3)

    def test_input_is_not_mutated(self):
        # 検査は入力の辞書を書き換えない
        wf = {"1": _node("A"), "2": _node("B", {"x": ["1", 0]})}
        before = copy.deepcopy(wf)
        comfy_workflow.check_workflow(wf)
        self.assertEqual(wf, before)

    def test_non_dict_workflow_raises_value_error(self):
        # ワークフローが辞書でなければ ValueError
        for bad in (None, [], "wf"):
            with self.subTest(workflow=bad):
                with self.assertRaises(ValueError):
                    comfy_workflow.check_workflow(bad)

    def test_non_string_node_id_raises_value_error(self):
        # ノードIDが文字列でなければ ValueError
        with self.assertRaises(ValueError):
            comfy_workflow.check_workflow({1: _node("A")})

    def test_non_dict_node_raises_value_error(self):
        # ノード定義が辞書でなければ ValueError
        with self.assertRaises(ValueError):
            comfy_workflow.check_workflow({"1": ["A"]})


if __name__ == "__main__":
    unittest.main()
