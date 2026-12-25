"""stop_plan.py の単体試験です。"""

import unittest

import stop_plan


# {"責務":"木の節を作る補助","処理":["parent と children を持つ辞書を返す"],"引数":{"parent":"親の pid（根なら None）","children":"子の pid の列"},"戻り値":"節の辞書","副作用":"なし","エラー":"なし"}
def _node(parent, children):
    return {"parent": parent, "children": list(children)}


class StopPlanTest(unittest.TestCase):

    # {"責務":"根だけの木で停止順が根の1件になることを検証する","処理":["子の無い根を計画して結果を確かめる"],"引数":{},"戻り値":"なし（unittest の結果で判定）","エラー":"結果が一致しない場合は失敗する"}
    def test_single_root_returns_only_root(self):
        tree = {"1": _node(None, [])}
        self.assertEqual(stop_plan.plan_stop(tree, "1"), ["1"])

    # {"責務":"一本道の木は最も深い子から順に並ぶことを検証する","処理":["1-2-3 の鎖を計画して順序を確かめる"],"引数":{},"戻り値":"なし","エラー":"順序が違う場合は失敗する"}
    def test_chain_stops_deepest_first(self):
        tree = {"1": _node(None, ["2"]), "2": _node("1", ["3"]), "3": _node("2", [])}
        self.assertEqual(stop_plan.plan_stop(tree, "1"), ["3", "2", "1"])

    # {"責務":"兄弟の順序が与えた子の順に従うことを検証する","処理":["根が子 2 と 3 を持つ木を計画する"],"引数":{},"戻り値":"なし","エラー":"順序が違う場合は失敗する"}
    def test_siblings_follow_children_order(self):
        tree = {"1": _node(None, ["2", "3"]), "2": _node("1", []), "3": _node("1", [])}
        self.assertEqual(stop_plan.plan_stop(tree, "1"), ["2", "3", "1"])

    # {"責務":"孫が子より先に並ぶ後順になることを検証する","処理":["1→[2,3]、2→[4] の木を計画する"],"引数":{},"戻り値":"なし","エラー":"後順になっていない場合は失敗する"}
    def test_grandchildren_come_before_their_parent(self):
        tree = {
            "1": _node(None, ["2", "3"]),
            "2": _node("1", ["4"]),
            "3": _node("1", []),
            "4": _node("2", []),
        }
        self.assertEqual(stop_plan.plan_stop(tree, "1"), ["4", "2", "3", "1"])

    # {"責務":"根が必ず最後に来ることを検証する","処理":["深さの違う木を計画し最後の要素を確かめる"],"引数":{},"戻り値":"なし","エラー":"根が最後でない場合は失敗する"}
    def test_root_is_always_last(self):
        tree = {
            "r": _node(None, ["a", "b"]),
            "a": _node("r", ["c"]),
            "b": _node("r", []),
            "c": _node("a", []),
        }
        order = stop_plan.plan_stop(tree, "r")
        self.assertEqual(order[-1], "r")
        self.assertEqual(len(order), 4)

    # {"責務":"根から到達できない節が計画に入らないことを検証する","処理":["別の根を持つ節を足して計画に含まれないことを確かめる"],"引数":{},"戻り値":"なし","エラー":"余分な節が入った場合は失敗する"}
    def test_unreachable_node_is_not_planned(self):
        tree = {"1": _node(None, ["2"]), "2": _node("1", []), "9": _node(None, [])}
        self.assertEqual(stop_plan.plan_stop(tree, "1"), ["2", "1"])

    # {"責務":"根が木に無い時の拒否を検証する","処理":["存在しない root を渡して ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_missing_root_raises(self):
        with self.assertRaises(ValueError):
            stop_plan.plan_stop({"1": _node(None, [])}, "2")

    # {"責務":"循環の拒否を検証する","処理":["子が祖先を指す木で ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_cycle_raises(self):
        tree = {"1": _node(None, ["2"]), "2": _node("1", ["3"]), "3": _node("2", ["1"])}
        with self.assertRaises(ValueError):
            stop_plan.plan_stop(tree, "1")

    # {"責務":"自分自身を子にする循環の拒否を検証する","処理":["自己参照の木で ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_self_loop_raises(self):
        tree = {"1": _node(None, ["1"])}
        with self.assertRaises(ValueError):
            stop_plan.plan_stop(tree, "1")

    # {"責務":"未知の子の拒否を検証する","処理":["木に無い pid を子に持つ節で ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_unknown_child_raises(self):
        tree = {"1": _node(None, ["7"])}
        with self.assertRaises(ValueError):
            stop_plan.plan_stop(tree, "1")

    # {"責務":"親子の参照の食い違いの拒否を検証する","処理":["子の parent が別の pid を指す木で ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_parent_mismatch_raises(self):
        tree = {"1": _node(None, ["2"]), "2": _node("3", []), "3": _node(None, [])}
        with self.assertRaises(ValueError):
            stop_plan.plan_stop(tree, "1")

    # {"責務":"未知の親の拒否を検証する","処理":["木に無い親を指す節で ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_unknown_parent_raises(self):
        tree = {"1": _node("9", [])}
        with self.assertRaises(ValueError):
            stop_plan.plan_stop(tree, "1")

    # {"責務":"tree が辞書でない時の拒否を検証する","処理":["リストを tree に渡して ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_tree_not_dict_raises(self):
        with self.assertRaises(ValueError):
            stop_plan.plan_stop([], "1")

    # {"責務":"root が文字列でない時の拒否を検証する","処理":["整数の root を渡して ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_root_not_str_raises(self):
        with self.assertRaises(ValueError):
            stop_plan.plan_stop({"1": _node(None, [])}, 1)

    # {"責務":"節が辞書でない時の拒否を検証する","処理":["節に文字列を入れて ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_node_not_dict_raises(self):
        with self.assertRaises(ValueError):
            stop_plan.plan_stop({"1": "x"}, "1")

    # {"責務":"children が列でない時の拒否を検証する","処理":["children に文字列を入れて ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_children_not_list_raises(self):
        with self.assertRaises(ValueError):
            stop_plan.plan_stop({"1": {"parent": None, "children": "2"}}, "1")

    # {"責務":"深い鎖でも再帰上限に当たらないことを検証する","処理":["3000 段の鎖を計画して件数と根の位置を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外や件数の違いがあれば失敗する"}
    def test_deep_chain_does_not_hit_recursion_limit(self):
        size = 3000
        tree = {}
        for i in range(size):
            parent = str(i - 1) if i > 0 else None
            children = [str(i + 1)] if i < size - 1 else []
            tree[str(i)] = _node(parent, children)
        order = stop_plan.plan_stop(tree, "0")
        self.assertEqual(len(order), size)
        self.assertEqual(order[-1], "0")
        self.assertEqual(order[0], str(size - 1))

    # {"責務":"停止順の手順の文と件数を検証する","処理":["3件の停止順から件数と手順の文を確かめる"],"引数":{},"戻り値":"なし","エラー":"文や件数が違う場合は失敗する"}
    def test_summary_labels_children_and_root(self):
        got = stop_plan.stop_summary(["3", "2", "1"])
        self.assertEqual(got["count"], 3)
        self.assertEqual(got["steps"], ["子プロセス 3 を止める", "子プロセス 2 を止める", "根のプロセス 1 を止める"])

    # {"責務":"空の停止順の要約を検証する","処理":["空の列から件数0と空の手順を確かめる"],"引数":{},"戻り値":"なし","エラー":"結果が違う場合は失敗する"}
    def test_summary_of_empty_order(self):
        self.assertEqual(stop_plan.stop_summary([]), {"count": 0, "steps": []})

    # {"責務":"停止順が列でない時の拒否を検証する","処理":["文字列を渡して ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_summary_rejects_non_list(self):
        with self.assertRaises(ValueError):
            stop_plan.stop_summary("1")

    # {"責務":"要素が文字列でない時の拒否を検証する","処理":["整数を含む列で ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_summary_rejects_non_str_item(self):
        with self.assertRaises(ValueError):
            stop_plan.stop_summary(["1", 2])

    # {"責務":"停止順の重複の拒否を検証する","処理":["同じ pid を2回含む列で ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_summary_rejects_duplicates(self):
        with self.assertRaises(ValueError):
            stop_plan.stop_summary(["2", "2", "1"])


if __name__ == "__main__":
    unittest.main()
