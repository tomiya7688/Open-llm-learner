# node_graph_check の試験（G1）。正しい例と、id の重複・端点の欠落・次元の不一致・出口が無い場合などを確かめる。
# 外部への通信は行わない。実行は core/cmd/mods/train で python3 -m unittest test_node_graph_check -q。
# {"責務":{"module":"直列の DSL の検査が、正しい例を通し、誤りを問題として返すことを確かめる"},
#  "処理":["正しい例は問題が空の列になることを確かめる","各誤りの場合に該当する問題が含まれることを確かめる"],
#  "補足":"問題の文字列は日本語なので、部分一致で確かめる。"}
import unittest

from node_graph_check import check_graph


# {"責務":{"_good_dsl":"試験の基礎になる正しい直列の DSL を作る"},
#  "処理":["embed・block・head の三つの節と、二本の接続を作る"],
#  "戻り値":{"DSL":"正しい直列の DSL の辞書"},
#  "副作用":"なし"}
def _good_dsl():
    return {
        "format": "text-eater.graph",
        "version": 1,
        "nodes": [
            {"id": "in", "type": "embed", "params": {"dim": 128}},
            {"id": "b1", "type": "block", "params": {"arch": "gru", "dim": 128}},
            {"id": "out", "type": "head", "params": {"vocab": 4096, "dim": 128}},
        ],
        "edges": [["in", "b1"], ["b1", "out"]],
    }


# {"責務":{"CheckGraphTest":"直列の DSL の検査の各規則を試験する"},
#  "処理":["正しい例、id の重複、種類の未知、端点の欠落、次元の不一致、出口が無い、分岐、循環などを個別に試験する"],
#  "副作用":"なし"}
class CheckGraphTest(unittest.TestCase):

    # 正しい直列の例は問題が無く、空の列を返すこと
    def test_valid_chain_returns_no_problems(self):
        self.assertEqual(check_graph(_good_dsl()), [])

    # 節が一つだけ（入口と出口が同じ）の鎖も正しいこと
    def test_single_node_chain_is_valid(self):
        dsl = {"nodes": [{"id": "only", "type": "head", "params": {"vocab": 10}}], "edges": []}
        self.assertEqual(check_graph(dsl), [])

    # id が重複すると問題になること
    def test_duplicate_id_is_reported(self):
        dsl = _good_dsl()
        dsl["nodes"][2]["id"] = "b1"
        problems = check_graph(dsl)
        self.assertTrue(any("重複" in p and "b1" in p for p in problems), problems)

    # 未知の種類は未実装として問題になること
    def test_unknown_type_is_reported(self):
        dsl = _good_dsl()
        dsl["nodes"][1]["type"] = "transformer_xl"
        problems = check_graph(dsl)
        self.assertTrue(any("未知" in p and "transformer_xl" in p for p in problems), problems)

    # 接続の端点が存在しない節を指すと問題になること
    def test_missing_endpoint_is_reported(self):
        dsl = _good_dsl()
        dsl["edges"] = [["in", "b1"], ["b1", "ghost"]]
        problems = check_graph(dsl)
        self.assertTrue(any("端点が存在しません" in p and "ghost" in p for p in problems), problems)

    # 次元が合わない接続は問題になること
    def test_dim_mismatch_is_reported(self):
        dsl = _good_dsl()
        dsl["nodes"][1]["params"]["dim"] = 64
        problems = check_graph(dsl)
        self.assertTrue(any("次元が合いません" in p and "b1" in p for p in problems), problems)

    # 出口が無い（循環で全ての節が出口を持たない）と問題になること
    def test_no_exit_is_reported(self):
        dsl = {
            "nodes": [
                {"id": "a", "type": "block", "params": {"dim": 8}},
                {"id": "b", "type": "block", "params": {"dim": 8}},
            ],
            "edges": [["a", "b"], ["b", "a"]],
        }
        problems = check_graph(dsl)
        self.assertTrue(any("出口がありません" in p for p in problems), problems)

    # 出口が二つあると問題になること（入口は一つ）
    def test_two_exits_are_reported(self):
        dsl = {
            "nodes": [
                {"id": "in", "type": "embed", "params": {"dim": 8}},
                {"id": "x", "type": "head", "params": {"dim": 8}},
                {"id": "y", "type": "head", "params": {"dim": 8}},
            ],
            "edges": [["in", "x"], ["in", "y"]],
        }
        problems = check_graph(dsl)
        self.assertTrue(any("出口は一つ" in p for p in problems), problems)
        self.assertTrue(any("分岐" in p for p in problems), problems)

    # 入口が二つ（離れた二本の鎖）は問題になること
    def test_two_entries_are_reported(self):
        dsl = {
            "nodes": [
                {"id": "a", "type": "embed", "params": {"dim": 8}},
                {"id": "b", "type": "head", "params": {"dim": 8}},
            ],
            "edges": [],
        }
        problems = check_graph(dsl)
        self.assertTrue(any("入口は一つ" in p for p in problems), problems)

    # 次元の省略（不明）は判定せず、問題にならないこと
    def test_unknown_dim_is_not_judged(self):
        dsl = _good_dsl()
        del dsl["nodes"][2]["params"]["dim"]
        self.assertEqual(check_graph(dsl), [])

    # dim が正の整数でない値は問題になること
    def test_invalid_dim_value_is_reported(self):
        dsl = _good_dsl()
        dsl["nodes"][0]["params"]["dim"] = -4
        problems = check_graph(dsl)
        self.assertTrue(any("dim は正の整数" in p and "in" in p for p in problems), problems)

    # 辞書でない入力、nodes や edges の欠落は例外でなく問題として返ること
    def test_malformed_input_is_reported_not_raised(self):
        self.assertTrue(check_graph(None))
        self.assertTrue(any("nodes がありません" in p for p in check_graph({"edges": []})))
        self.assertTrue(any("edges がありません" in p for p in check_graph({"nodes": []})))
        self.assertTrue(any("一つもありません" in p for p in check_graph({"nodes": [], "edges": []})))

    # 接続の形が [from, to] でない、または端点が文字列でない時も例外にならないこと
    def test_malformed_edge_is_reported_not_raised(self):
        dsl = _good_dsl()
        dsl["edges"] = [["in"], [["x"], "b1"]]
        problems = check_graph(dsl)
        self.assertTrue(any("[from, to]" in p for p in problems), problems)
        self.assertTrue(any("端点が存在しません" in p for p in problems), problems)


if __name__ == "__main__":
    unittest.main()
