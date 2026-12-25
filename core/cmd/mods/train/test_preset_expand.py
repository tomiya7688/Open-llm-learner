# preset_expand の検証・展開・順序決定を確かめる標準ライブラリの単体試験
import unittest

from preset_expand import expand_preset, topo_order, validate_preset


# 試験用の正しいプリセットを作る。各試験で必要な箇所だけ書き換える
def _good_preset():
    return {
        "name": "説明用プリセット",
        "agents": [
            {"id": "writer", "role": "文章を書く"},
            {"id": "checker", "role": "内容を確かめる"},
        ],
        "files": [
            {"path": "notes/b.md", "from": "defaults"},
            {"path": "a.txt", "from": "defaults"},
        ],
    }


class ValidatePresetTest(unittest.TestCase):
    # 正しいプリセットには問題が無いこと
    def test_valid_preset_has_no_problems(self):
        self.assertEqual(validate_preset(_good_preset()), [])

    # dict 以外は一件の問題として返ること
    def test_non_dict_is_problem(self):
        problems = validate_preset(["not", "dict"])
        self.assertEqual(len(problems), 1)
        self.assertIn("dict", problems[0])

    # name が文字列でなければ問題になること
    def test_name_must_be_str(self):
        preset = _good_preset()
        preset["name"] = 3
        self.assertTrue(any("name" in p for p in validate_preset(preset)))

    # agents がリストでなければ問題になること
    def test_agents_must_be_list(self):
        preset = _good_preset()
        preset["agents"] = "writer"
        self.assertTrue(any("agents" in p for p in validate_preset(preset)))

    # files がリストでなければ問題になること
    def test_files_must_be_list(self):
        preset = _good_preset()
        preset["files"] = None
        self.assertTrue(any("files" in p for p in validate_preset(preset)))

    # エージェント id が重複すると問題になること
    def test_duplicate_agent_id_is_problem(self):
        preset = _good_preset()
        preset["agents"].append({"id": "writer", "role": "別の役割"})
        problems = validate_preset(preset)
        self.assertTrue(any("重複" in p and "writer" in p for p in problems))

    # エージェントの role が無ければ問題になること
    def test_agent_role_must_be_str(self):
        preset = _good_preset()
        preset["agents"][0] = {"id": "writer"}
        self.assertTrue(any("role" in p for p in validate_preset(preset)))

    # エージェントの id が文字列でなければ問題になること
    def test_agent_id_must_be_str(self):
        preset = _good_preset()
        preset["agents"][0] = {"id": 1, "role": "役割"}
        self.assertTrue(any("id" in p for p in validate_preset(preset)))

    # 先頭の / の絶対パスは問題になること
    def test_absolute_path_is_problem(self):
        preset = _good_preset()
        preset["files"][0]["path"] = "/etc/passwd"
        self.assertTrue(any("相対" in p for p in validate_preset(preset)))

    # .. を含むパスは問題になること
    def test_parent_traversal_is_problem(self):
        preset = _good_preset()
        preset["files"][0]["path"] = "notes/../../secret.txt"
        self.assertTrue(any("相対" in p for p in validate_preset(preset)))

    # バックスラッシュで始まるパスも絶対扱いで問題になること
    def test_backslash_leading_path_is_problem(self):
        preset = _good_preset()
        preset["files"][0]["path"] = "\\server\\share"
        self.assertTrue(any("相対" in p for p in validate_preset(preset)))

    # 名前に .. を含むだけのパスは親への移動ではないので問題にならないこと
    def test_dotdot_inside_name_is_allowed(self):
        preset = _good_preset()
        preset["files"][0]["path"] = "notes/a..b.md"
        self.assertEqual(validate_preset(preset), [])

    # 同じパスが二度あると問題になること
    def test_duplicate_file_path_is_problem(self):
        preset = _good_preset()
        preset["files"].append({"path": "a.txt", "from": "other"})
        self.assertTrue(any("重複" in p for p in validate_preset(preset)))

    # files の path が文字列でなければ問題になること
    def test_file_path_must_be_str(self):
        preset = _good_preset()
        preset["files"][0]["path"] = None
        self.assertTrue(any("path" in p for p in validate_preset(preset)))

    # 複数の問題は途中で止まらず全件返ること
    def test_all_problems_are_collected(self):
        preset = {"name": 1, "agents": [], "files": [{"path": "/x", "from": "y"}]}
        self.assertGreaterEqual(len(validate_preset(preset)), 2)


class ExpandPresetTest(unittest.TestCase):
    # 展開結果のファイルは path の昇順に並ぶこと
    def test_project_files_are_sorted(self):
        result = expand_preset(_good_preset())
        self.assertEqual(result["project_files"], ["a.txt", "notes/b.md"])

    # エージェントは定義順のまま id を返すこと
    def test_agents_keep_definition_order(self):
        result = expand_preset(_good_preset())
        self.assertEqual(result["agents"], ["writer", "checker"])

    # 問題のあるプリセットは ValueError になること
    def test_invalid_preset_raises_value_error(self):
        preset = _good_preset()
        preset["files"][0]["path"] = "../escape"
        with self.assertRaises(ValueError) as ctx:
            expand_preset(preset)
        self.assertIn("相対", str(ctx.exception))

    # 空のエージェントと空のファイルでも展開できること
    def test_empty_lists_expand_to_empty(self):
        preset = {"name": "空", "agents": [], "files": []}
        self.assertEqual(expand_preset(preset), {"project_files": [], "agents": []})

    # 展開は入力の dict を書き換えないこと
    def test_expand_does_not_mutate_input(self):
        preset = _good_preset()
        expand_preset(preset)
        self.assertEqual(preset["files"][0]["path"], "notes/b.md")


class TopoOrderTest(unittest.TestCase):
    # 依存が無ければ名前順になること
    def test_no_edges_gives_name_order(self):
        self.assertEqual(topo_order(["c", "a", "b"], []), ["a", "b", "c"])

    # 依存に従い、a が b より前に来ること
    def test_edge_places_a_before_b(self):
        self.assertEqual(topo_order(["b", "a"], [("a", "b")]), ["a", "b"])

    # 線形の鎖は鎖の順になること
    def test_chain_order(self):
        order = topo_order(["c", "b", "a"], [("a", "b"), ("b", "c")])
        self.assertEqual(order, ["a", "b", "c"])

    # 同時に実行可能なノードは名前順で並ぶこと
    def test_ties_broken_by_name(self):
        order = topo_order(["z", "m", "a", "k"], [("z", "k")])
        self.assertEqual(order, ["a", "m", "z", "k"])

    # 循環は ValueError で日本語の説明を含むこと
    def test_cycle_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            topo_order(["a", "b"], [("a", "b"), ("b", "a")])
        self.assertIn("循環", str(ctx.exception))

    # 自己ループも循環として扱うこと
    def test_self_loop_is_cycle(self):
        with self.assertRaises(ValueError):
            topo_order(["a"], [("a", "a")])

    # 未知のノードを含む辺は ValueError になること
    def test_unknown_node_in_edge_raises(self):
        with self.assertRaises(ValueError) as ctx:
            topo_order(["a"], [("a", "x")])
        self.assertIn("未知", str(ctx.exception))

    # nodes が文字列のリストでなければ ValueError になること
    def test_nodes_must_be_list_of_str(self):
        with self.assertRaises(ValueError):
            topo_order(["a", 1], [])

    # nodes に重複があれば ValueError になること
    def test_duplicate_nodes_raise(self):
        with self.assertRaises(ValueError):
            topo_order(["a", "a"], [])

    # 辺が二要素でなければ ValueError になること
    def test_edge_must_have_two_items(self):
        with self.assertRaises(ValueError):
            topo_order(["a", "b"], [("a", "b", "c")])

    # 同じ依存が重複しても結果が変わらないこと
    def test_duplicate_edges_are_harmless(self):
        order = topo_order(["a", "b"], [("a", "b"), ("a", "b")])
        self.assertEqual(order, ["a", "b"])

    # 空のグラフは空の順序になること
    def test_empty_graph(self):
        self.assertEqual(topo_order([], []), [])


if __name__ == "__main__":
    unittest.main()
