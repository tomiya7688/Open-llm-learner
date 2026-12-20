# node_graph_compile の試験（G2）。正しい直列の変換、検査に通らない入力で ValueError、出力の cfg の形を確かめる。
# 外部への通信は行わない。実行は core/cmd/mods/train で python3 -m unittest test_node_graph_compile test_node_graph_check -q。
# {"責務":{"module":"直列の DSL から trainer の cfg への変換が正しく、誤りを ValueError にすることを確かめる"},
#  "処理":["正しい例の arch・d_model・n_layer・n_head を確かめる","検査に通らない・形式の違う入力で ValueError になることを確かめる"],
#  "補足":"ValueError の文字列は日本語なので、試験では型だけを確かめる。"}
import copy
import unittest

from node_graph_compile import compile_graph


# {"責務":{"_good_dsl":"試験の基礎になる正しい直列の DSL を作る（gru の二層、dim 128）"},
#  "処理":["embed・block 二つ・head の四つの節と、三本の接続を作る"],
#  "戻り値":{"DSL":"正しい直列の DSL の辞書"},
#  "副作用":"なし"}
def _good_dsl():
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


# {"責務":{"NodeGraphCompileTest":"直列の DSL から cfg への変換の正しさと、拒否の規則を試験する"},
#  "処理":["正しい変換の値を確かめる","検査に通らない入力、形式違い、arch の混在などで ValueError になることを確かめる"],
#  "副作用":"なし"}
class NodeGraphCompileTest(unittest.TestCase):
    # {"責務":{"test_serial_maps_to_cfg":"正しい直列の DSL が arch・d_model・n_layer・n_head を持つ cfg になる"},
    #  "処理":["変換を行う","arch が gru、d_model が 128、n_layer が 2、n_head が 4 であることを確かめる"],
    #  "副作用":"なし"}
    def test_serial_maps_to_cfg(self):
        cfg = compile_graph(_good_dsl())
        self.assertEqual(cfg["arch"], "gru")
        self.assertEqual(cfg["d_model"], 128)
        self.assertEqual(cfg["n_layer"], 2)
        self.assertEqual(cfg["n_head"], 4)

    # {"責務":{"test_output_has_arch":"出力の cfg は必ず arch を持つ"},
    #  "処理":["n_head を省いた DSL を変換する","arch があり、n_head が無いことを確かめる"],
    #  "副作用":"なし"}
    def test_output_has_arch_without_n_head(self):
        dsl = _good_dsl()
        for node in dsl["nodes"]:
            node.get("params", {}).pop("n_head", None)
        cfg = compile_graph(dsl)
        self.assertIn("arch", cfg)
        self.assertNotIn("n_head", cfg)

    # {"責務":{"test_rejects_failed_check":"G1 の検査に通らない入力（循環・未知の種類・端点の欠落）を ValueError にする"},
    #  "処理":["循環、未知の種類、端点の欠落の三つの DSL を作る","どれも ValueError になることを確かめる"],
    #  "副作用":"なし"}
    def test_rejects_failed_check(self):
        cyclic = _good_dsl()
        cyclic["edges"].append(["out", "in"])
        unknown = _good_dsl()
        unknown["nodes"][1]["type"] = "attention"
        missing = _good_dsl()
        missing["edges"].append(["b2", "nowhere"])
        for dsl in (cyclic, unknown, missing):
            with self.subTest(dsl=dsl["edges"]):
                with self.assertRaises(ValueError):
                    compile_graph(dsl)

    # {"責務":{"test_rejects_exit_not_head":"出口が head でない時（規則 6）は ValueError にする"},
    #  "処理":["出口を block にした DSL を作る","ValueError になることを確かめる"],
    #  "副作用":"なし"}
    def test_rejects_exit_not_head(self):
        dsl = _good_dsl()
        dsl["nodes"][-1]["type"] = "block"
        dsl["nodes"][-1]["params"] = {"arch": "gru", "dim": 128}
        with self.assertRaises(ValueError):
            compile_graph(dsl)

    # {"責務":{"test_rejects_mixed_arch":"block の arch が混在する時は ValueError にする"},
    #  "処理":["二つ目の block の arch を lstm に変えた DSL を作る","ValueError になることを確かめる"],
    #  "副作用":"なし"}
    def test_rejects_mixed_arch(self):
        dsl = _good_dsl()
        dsl["nodes"][2]["params"]["arch"] = "lstm"
        with self.assertRaises(ValueError):
            compile_graph(dsl)

    # {"責務":{"test_rejects_unknown_arch":"block の arch が trainer に無い時は ValueError にする"},
    #  "処理":["arch を未知の名前にした DSL を作る","ValueError になることを確かめる"],
    #  "副作用":"なし"}
    def test_rejects_unknown_arch(self):
        dsl = _good_dsl()
        dsl["nodes"][1]["params"]["arch"] = "rnn9"
        with self.assertRaises(ValueError):
            compile_graph(dsl)

    # {"責務":{"test_rejects_missing_block_dim":"block に dim が無い時は ValueError にする"},
    #  "処理":["一つの block から dim を消した DSL を作る","検査は通るが、変換で ValueError になることを確かめる"],
    #  "副作用":"なし"}
    def test_rejects_missing_block_dim(self):
        dsl = _good_dsl()
        del dsl["nodes"][1]["params"]["dim"]
        with self.assertRaises(ValueError):
            compile_graph(dsl)

    # {"責務":{"test_rejects_wrong_format":"format が想定と違う時は ValueError にする"},
    #  "処理":["format を別の値にした DSL を作る","ValueError になることを確かめる"],
    #  "副作用":"なし"}
    def test_rejects_wrong_format(self):
        dsl = copy.deepcopy(_good_dsl())
        dsl["format"] = "other.graph"
        with self.assertRaises(ValueError):
            compile_graph(dsl)

    # {"責務":{"test_rejects_no_block":"block が一つも無い時は ValueError にする"},
    #  "処理":["embed と head だけの直列を作る","ValueError になることを確かめる"],
    #  "副作用":"なし"}
    def test_rejects_no_block(self):
        dsl = {
            "format": "text-eater.graph",
            "version": 1,
            "nodes": [
                {"id": "in", "type": "embed", "params": {"dim": 64}},
                {"id": "out", "type": "head", "params": {"vocab": 10, "dim": 64}},
            ],
            "edges": [["in", "out"]],
        }
        with self.assertRaises(ValueError):
            compile_graph(dsl)


if __name__ == "__main__":
    unittest.main()
