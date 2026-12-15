#!/usr/bin/env python3
# MoE の書き出し計画の検査（U3510）の試験: check_plan の境界（形の一致・不一致、名前の重複、層の欠けと範囲外、不正な引数）を確かめる。
# {"責務":{"MoeGgufPlanBoundaryTest":"check_plan が境界の値で、問題の無い計画と問題のある計画を正しく分け、不正な引数を例外で拒否することを確かめる"},
#  "処理":["expert_tensor_names で作った正しい計画では問題が無いことを確かめる","形・名前・層の番号・層の欠けの各問題が見つかることを確かめる","n_layer と plan の型の境界を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"},
#  "補足":["moe_gguf_plan.py が無い時は、この試験の全体を unittest.skip で飛ばす（別の作業者が作成中）","既存の test_moe_gguf_plan.py は無かったため、このファイルは新規に作った"]}
import importlib.util
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

# moe_gguf_plan.py が有るかを、読み込まずに確かめる（無い時は試験を skip する）
_HAS_PLAN = importlib.util.find_spec("moe_gguf_plan") is not None
if _HAS_PLAN:
    import moe_gguf_plan  # noqa: E402


# {"責務":{"_plan":"expert_tensor_names の出力を層ごとに並べ、形を入れた書き出し計画の辞書を作る"},
#  "処理":["層ごとに expert_tensor_names の tensors を集める","gate と up は [expert 数, ffn, embd]、down は [expert 数, embd, ffn] の形を入れる","n_layer・expert_count・tensors を持つ辞書にする"],
#  "引数":{"n_layer":"層の数","expert_count":"expert の数","ffn":"中間の次元","embd":"埋め込みの次元"},
#  "戻り値":{"型":"dict","値":"check_plan に渡せる計画"},
#  "副作用":{},"エラー":{}}
def _plan(n_layer, expert_count=2, ffn=4, embd=8):
    tensors = []
    for layer in range(n_layer):
        for t in moe_gguf_plan.expert_tensor_names(layer, expert_count)["tensors"]:
            shape = [expert_count, embd, ffn] if t["part"] == "down" else [expert_count, ffn, embd]
            tensors.append(dict(t, shape=shape))
    return {"n_layer": n_layer, "expert_count": expert_count, "tensors": tensors}


@unittest.skipUnless(_HAS_PLAN, "moe_gguf_plan.py が無いため MoE の計画の試験を飛ばす（別の作業者が作成中）")
class MoeGgufPlanBoundaryTest(unittest.TestCase):
    # {"責務":{"test_valid_plan_has_no_problems":"形が揃い、名前が重複せず、層が揃った計画では問題が見つからないことを確かめる"},"処理":["二層と三層の正しい計画を作る","check_plan の結果が空の list であることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_valid_plan_has_no_problems(self):
        self.assertEqual(moe_gguf_plan.check_plan(_plan(2)), [])
        self.assertEqual(moe_gguf_plan.check_plan(_plan(3)), [])

    # {"責務":{"test_single_layer_boundary":"層の数の下限 1（層が一つだけ）の計画が問題にならないことを確かめる（境界）"},"処理":["n_layer を 1 にした正しい計画を作る","問題が無いことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_single_layer_boundary(self):
        self.assertEqual(moe_gguf_plan.check_plan(_plan(1)), [])

    # {"責務":{"test_shape_mismatch_is_found":"gate と up の形が違う時に、問題として見つけることを確かめる（境界）"},"処理":["層 1 の gate の最後の次元を一つ増やす","問題が一つ以上見つかることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_shape_mismatch_is_found(self):
        plan = _plan(2)
        gate = next(t for t in plan["tensors"] if t["layer"] == 1 and t["part"] == "gate")
        gate["shape"] = [2, 4, 9]
        self.assertGreaterEqual(len(moe_gguf_plan.check_plan(plan)), 1)

    # {"責務":{"test_expert_dimension_mismatch_is_found":"形の先頭が expert_count と違う時に、問題として見つけることを確かめる（境界）"},"処理":["層 0 の down の先頭を 3 にする","問題が一つ以上見つかることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_expert_dimension_mismatch_is_found(self):
        plan = _plan(2)
        down = next(t for t in plan["tensors"] if t["layer"] == 0 and t["part"] == "down")
        down["shape"] = [3, 8, 4]
        self.assertGreaterEqual(len(moe_gguf_plan.check_plan(plan)), 1)

    # {"責務":{"test_duplicate_name_is_found":"同じ名前のテンソルが二度現れる時に、問題として見つけることを確かめる"},"処理":["層 1 の gate の名前を層 0 の gate と同じにする","重複の問題が含まれることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_duplicate_name_is_found(self):
        plan = _plan(2)
        first = next(t for t in plan["tensors"] if t["layer"] == 0 and t["part"] == "gate")
        second = next(t for t in plan["tensors"] if t["layer"] == 1 and t["part"] == "gate")
        second["name"] = first["name"]
        problems = moe_gguf_plan.check_plan(plan)
        self.assertTrue(any("重複" in p for p in problems))

    # {"責務":{"test_missing_middle_layer_is_found":"層 1 の全部位が抜けた計画を、欠けた層として見つけることを確かめる（境界）"},"処理":["三層の計画から層 1 の欄を取り除く","「欠けています」の問題が含まれることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_missing_middle_layer_is_found(self):
        plan = _plan(3)
        plan["tensors"] = [t for t in plan["tensors"] if t["layer"] != 1]
        problems = moe_gguf_plan.check_plan(plan)
        self.assertTrue(any("欠けています" in p for p in problems))

    # {"責務":{"test_layer_out_of_range_is_found":"層の番号が 0 から n_layer - 1 の外（最後の次の番号）の時に、問題として見つけることを確かめる（境界）"},"処理":["二層の計画の層 0 を層 2（範囲外）に変える","「範囲外」の問題が含まれることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_layer_out_of_range_is_found(self):
        plan = _plan(2)
        plan["tensors"][0]["layer"] = 2
        problems = moe_gguf_plan.check_plan(plan)
        self.assertTrue(any("範囲外" in p for p in problems))

    # {"責務":{"test_reject_bad_plan_arguments":"plan が辞書でない時と n_layer が 0 の時に、例外で拒否することを確かめる（境界）"},"処理":["plan を list にする","n_layer を 0 にする","それぞれ ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_bad_plan_arguments(self):
        with self.assertRaises(ValueError):
            moe_gguf_plan.check_plan([])
        plan = _plan(1)
        plan["n_layer"] = 0
        with self.assertRaises(ValueError):
            moe_gguf_plan.check_plan(plan)


if __name__ == "__main__":
    unittest.main()
