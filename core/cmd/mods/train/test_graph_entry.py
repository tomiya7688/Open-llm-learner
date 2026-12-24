# graph_entry の試験（N203）。graph が無い要求は変えない、正しい graph で構造を置き換える、不正な graph は ValueError にする。
# 外部への通信や学習は行わない。実行は core/cmd/mods/train で python3 -m unittest test_graph_entry -q。
# {"責務":{"module":"学習の要求への graph 接続が、無い時は従来どおり、有る時は構造を置き換え、不正な時は ValueError になることを確かめる"},
#  "処理":["graph が無い要求は同じ内容で返ることを確かめる","正しい graph で arch・d_model・n_layer・n_head が置き換わることを確かめる","不正な graph で ValueError になることを確かめる"],
#  "補足":"ValueError の文字列は日本語なので、試験では型と先頭の語だけを確かめる。"}
import copy
import unittest

from graph_entry import apply_graph_to_request


# {"責務":{"_good_graph":"試験の基礎になる正しい直列の graph を作る（gru の二層、dim 128、n_head 4）"},
#  "処理":["embed・block 二つ・head の四つの節と、三本の接続を作る"],
#  "戻り値":{"graph":"正しい直列の DSL の辞書"},
#  "副作用":"なし"}
def _good_graph():
    return {
        "format": "text-eater.graph",
        "version": 1,
        "nodes": [
            {"id": "in", "type": "embed", "params": {"dim": 128}},
            {"id": "b1", "type": "block", "params": {"arch": "gru", "dim": 128, "n_head": 4}},
            {"id": "b2", "type": "block", "params": {"arch": "gru", "dim": 128, "n_head": 4}},
            {"id": "out", "type": "head", "params": {"vocab": 4096, "dim": 128}},
        ],
        "edges": [["in", "b1"], ["b1", "b2"], ["b2", "out"]],
    }


# {"責務":{"GraphEntryTest":"学習の要求への graph 接続の正しさと、拒否の規則を試験する"},
#  "処理":["graph が無い・null の要求は変わらないことを確かめる","正しい graph で構造の設定が置き換わり、graph の鍵が消えることを確かめる","graph に n_head が無い時は要求の n_head も消えることを確かめる","不正な graph で ValueError になることを確かめる"],
#  "補足":"元の要求の辞書が変わらないことも確かめる。"}
class GraphEntryTest(unittest.TestCase):
    # {"責務":{"test_absent_graph_unchanged":"graph が無い要求は、同じ内容の辞書として返る"},
    #  "処理":["graph の無い要求を作り、適用後と比べる"],
    #  "副作用":"なし"}
    def test_absent_graph_unchanged(self):
        req = {"out_dir": "x", "arch": "lstm", "d_model": 64, "n_layer": 2, "n_head": 4}
        before = copy.deepcopy(req)
        out = apply_graph_to_request(req)
        self.assertEqual(out, before)
        self.assertEqual(req, before)

    # {"責務":{"test_null_graph_unchanged":"graph が null の要求は、無い時と同じく変わらない"},
    #  "処理":["graph を None にした要求を適用し、内容が変わらないことを確かめる"],
    #  "副作用":"なし"}
    def test_null_graph_unchanged(self):
        req = {"out_dir": "x", "arch": "lstm", "graph": None}
        self.assertEqual(apply_graph_to_request(req), {"out_dir": "x", "arch": "lstm", "graph": None})

    # {"責務":{"test_valid_graph_replaces_structure":"正しい graph は構造の設定を置き換え、graph の鍵を消し、他の鍵は残す"},
    #  "処理":["arch・d_model・n_layer・n_head を持つ要求に graph を入れて適用する","cfg の値に置き換わり、graph が消え、out_dir が残ることを確かめる","元の要求の辞書が変わらないことを確かめる"],
    #  "副作用":"なし"}
    def test_valid_graph_replaces_structure(self):
        req = {"out_dir": "x", "arch": "lstm", "d_model": 64, "n_layer": 1, "n_head": 2, "graph": _good_graph()}
        original = copy.deepcopy(req)
        out = apply_graph_to_request(req)
        self.assertEqual(out["arch"], "gru")
        self.assertEqual(out["d_model"], 128)
        self.assertEqual(out["n_layer"], 2)
        self.assertEqual(out["n_head"], 4)
        self.assertNotIn("graph", out)
        self.assertEqual(out["out_dir"], "x")
        self.assertEqual(req, original)

    # {"責務":{"test_valid_graph_without_n_head_drops_request_n_head":"graph に n_head が無い時は、要求の n_head も消して既定値に任せる"},
    #  "処理":["n_head を持たない graph を作り、要求の n_head 入りで適用する","出力に n_head が無いことを確かめる"],
    #  "副作用":"なし"}
    def test_valid_graph_without_n_head_drops_request_n_head(self):
        graph = _good_graph()
        for node in graph["nodes"]:
            node["params"].pop("n_head", None)
        out = apply_graph_to_request({"n_head": 8, "graph": graph})
        self.assertNotIn("n_head", out)
        self.assertEqual(out["arch"], "gru")
        self.assertEqual(out["n_layer"], 2)

    # {"責務":{"test_invalid_graph_raises_value_error":"検査に通らない graph は、日本語の ValueError になる"},
    #  "処理":["出口が head でない graph を作り、ValueError になることを確かめる","graph が辞書でない時も ValueError になることを確かめる"],
    #  "副作用":"なし"}
    def test_invalid_graph_raises_value_error(self):
        bad = _good_graph()
        bad["edges"] = [["in", "b1"], ["b1", "b2"]]  # 出口（head）への接続が無い
        with self.assertRaises(ValueError) as cm:
            apply_graph_to_request({"graph": bad})
        self.assertIn("graph の変換に失敗しました", str(cm.exception))
        with self.assertRaises(ValueError):
            apply_graph_to_request({"graph": "not-a-dict"})


if __name__ == "__main__":
    unittest.main()
