# 追加学習（続き）の要求にある graph の鍵（N204）の試験。元の成果物の保存先（init_model_dir）を持つ要求でも、graph が学習の設定に変わり、保存先は変わらないことを確かめる。
# 外部への通信や学習は行わない。実行は core/cmd/mods/train で python3 -m unittest test_graph_continue_key -q。
# {"責務":{"module":"追加学習の要求の graph 鍵が、入口の apply_graph_to_request で学習の設定に変わり、続きの要素は保たれることを確かめる"},
#  "処理":["続きの要求（init_model_dir を含む）に graph を入れて変換する","graph を外した要求が同じ内容で返ることを確かめる","graph が null の要求は同じ内容で返ることを確かめる"],
#  "補足":"追加学習の画面は学習の op（train）へ送るため、入口の変換は通常の学習と同じ経路で働く。"}
import copy
import unittest

from graph_entry import GRAPH_KEY, apply_graph_to_request


# {"責務":{"_continue_graph_dsl":"追加学習の graph として使う、直列の DSL の辞書を作る"},
#  "処理":["embed・block・head の三つの節と、二本の接続を作る"],
#  "戻り値":{"graph":"正しい直列の DSL の辞書"},
#  "副作用":"なし"}
def _continue_graph_dsl():
    return {
        "format": "text-eater.graph",
        "version": 1,
        "nodes": [
            {"id": "in", "type": "embed", "params": {"dim": 48}},
            {"id": "b1", "type": "block", "params": {"arch": "gru", "dim": 48, "n_head": 2}},
            {"id": "out", "type": "head", "params": {"vocab": 2048, "dim": 48}},
        ],
        "edges": [["in", "b1"], ["b1", "out"]],
    }


# {"責務":{"ContinueGraphKeyTest":"追加学習の要求の graph 鍵が、入口で学習の設定に変わり、graph が無い・null の時は変わらないことを試験する"},
#  "処理":["続きの要求で graph が学習の設定に変わることを確かめる","graph が無い要求は同じ内容で返ることを確かめる","graph が null の要求は同じ内容で返ることを確かめる"],
#  "副作用":"なし"}
class ContinueGraphKeyTest(unittest.TestCase):
    # {"責務":{"test_continue_request_takes_graph_structure":"init_model_dir を持つ続きの要求は、graph の構造の設定に変わり、保存先と元の成果物の場所は保たれる"},
    #  "処理":["続きの要求に graph を入れて適用する","graph の鍵が消え、arch と d_model が graph の値になることを確かめる","init_model_dir と out_dir が変わらないことを確かめる"],
    #  "副作用":"なし"}
    def test_continue_request_takes_graph_structure(self):
        req = {
            "out_dir": "out_next",
            "init_model_dir": "out_prev",
            "arch": "lstm",
            "d_model": 32,
            "n_layer": 1,
            "n_head": 1,
            GRAPH_KEY: _continue_graph_dsl(),
        }
        out = apply_graph_to_request(req)
        self.assertNotIn(GRAPH_KEY, out)
        self.assertEqual(out["arch"], "gru")
        self.assertEqual(out["d_model"], 48)
        self.assertEqual(out["out_dir"], "out_next")
        self.assertEqual(out["init_model_dir"], "out_prev")

    # {"責務":{"test_continue_request_without_graph_is_unchanged":"graph を持たない続きの要求は、同じ内容のまま返り、元の辞書も変わらない"},
    #  "処理":["graph の無い続きの要求を適用し、返り値と元の辞書が変わらないことを確かめる"],
    #  "副作用":"なし"}
    def test_continue_request_without_graph_is_unchanged(self):
        req = {"out_dir": "out_next", "init_model_dir": "out_prev", "arch": "lstm", "d_model": 32, "n_layer": 1, "n_head": 1}
        before = copy.deepcopy(req)
        out = apply_graph_to_request(req)
        self.assertEqual(out, before)
        self.assertEqual(req, before)

    # {"責務":{"test_null_graph_is_unchanged":"graph が null の続きの要求は、構造の設定を変えずに同じ内容で返る"},
    #  "処理":["graph を null にした続きの要求を適用し、返り値が元の要求と同じことを確かめる"],
    #  "副作用":"なし"}
    def test_null_graph_is_unchanged(self):
        req = {"out_dir": "out_next", "init_model_dir": "out_prev", "arch": "lstm", "d_model": 32, GRAPH_KEY: None}
        out = apply_graph_to_request(req)
        self.assertEqual(out, req)


if __name__ == "__main__":
    unittest.main()
