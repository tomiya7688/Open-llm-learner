# 学習の要求の graph の鍵（N204）の試験。graph を入れた要求が非空の学習の設定になり、graph が無い要求は変わらないことを確かめる。
# 外部への通信や学習は行わない。実行は core/cmd/mods/train で python3 -m unittest test_graph_request_key -q。
# {"責務":{"module":"フロントが送る要求の graph 鍵が、入口の apply_graph_to_request で学習の設定に変わることを確かめる"},
#  "処理":["graph を入れた要求が非空の構造の設定になることを確かめる","graph が無い要求は同じ内容で返ることを確かめる"],
#  "補足":"鍵の名前は graph_entry.GRAPH_KEY（graph）と一致することも確かめる。"}
import copy
import unittest

from graph_entry import GRAPH_KEY, apply_graph_to_request


# {"責務":{"_graph_node_editor_dsl":"グラフエディタの toDsl が出す形に近い、直列の DSL の辞書を作る"},
#  "処理":["embed・block・head の三つの節と、二本の接続を作る"],
#  "戻り値":{"graph":"正しい直列の DSL の辞書"},
#  "副作用":"なし"}
def _graph_node_editor_dsl():
    return {
        "format": "text-eater.graph",
        "version": 1,
        "nodes": [
            {"id": "in", "type": "embed", "params": {"dim": 64}},
            {"id": "b1", "type": "block", "params": {"arch": "gru", "dim": 64, "n_head": 2}},
            {"id": "out", "type": "head", "params": {"vocab": 4096, "dim": 64}},
        ],
        "edges": [["in", "b1"], ["b1", "out"]],
    }


# {"責務":{"GraphRequestKeyTest":"学習の要求の graph 鍵が、入口で学習の設定に変わり、無い時は変わらないことを試験する"},
#  "処理":["鍵の名前が graph であることを確かめる","graph を入れた要求が非空の学習の設定になることを確かめる","graph が無い要求は同じ内容で返ることを確かめる"],
#  "副作用":"なし"}
class GraphRequestKeyTest(unittest.TestCase):
    # {"責務":{"test_key_name_is_graph":"入口が読む鍵の名前が graph であることを確かめる"},
    #  "処理":["GRAPH_KEY と文字列 graph を比べる"],
    #  "副作用":"なし"}
    def test_key_name_is_graph(self):
        self.assertEqual(GRAPH_KEY, "graph")

    # {"責務":{"test_graph_key_yields_non_empty_config":"graph 鍵を入れた要求は、構造の設定が入った非空の学習の設定になる"},
    #  "処理":["graph 鍵を入れた要求を適用する","graph 鍵が消え、arch と d_model が graph の値になることを確かめる"],
    #  "副作用":"なし"}
    def test_graph_key_yields_non_empty_config(self):
        req = {"out_dir": "x", "arch": "lstm", "d_model": 32, "n_layer": 1, "n_head": 1, "graph": _graph_node_editor_dsl()}
        out = apply_graph_to_request(req)
        self.assertNotIn(GRAPH_KEY, out)
        self.assertTrue(out)
        self.assertEqual(out["arch"], "gru")
        self.assertEqual(out["d_model"], 64)
        self.assertEqual(out["out_dir"], "x")

    # {"責務":{"test_no_graph_returns_request_unchanged":"graph の無い要求は、同じ内容のまま返り、元の辞書も変わらない"},
    #  "処理":["graph の無い要求を適用し、返り値と元の辞書が変わらないことを確かめる"],
    #  "副作用":"なし"}
    def test_no_graph_returns_request_unchanged(self):
        req = {"out_dir": "x", "arch": "lstm", "d_model": 32, "n_layer": 1, "n_head": 1}
        before = copy.deepcopy(req)
        out = apply_graph_to_request(req)
        self.assertEqual(out, before)
        self.assertEqual(req, before)


if __name__ == "__main__":
    unittest.main()
