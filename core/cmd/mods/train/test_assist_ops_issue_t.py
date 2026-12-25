"""assist_ops_issue_t の試験。"""

import unittest

from assist_ops_issue_t import OPS, run_propagate, run_recompute_count

# 連鎖 a -> b -> c のネットワーク（試験用）
CHAIN = {"deps": {"a": [], "b": ["a"], "c": ["b"]}}


class AssistOpsIssueTTest(unittest.TestCase):
    def test_ops_keys(self):
        # 操作名の対応表に2つの操作が登録されている
        self.assertEqual(
            set(OPS.keys()),
            {"utility_propagate", "utility_recompute_count"},
        )

    def test_propagate_sums_upstream(self):
        # 上流の値の合計で下流が再計算される
        params = {"net": CHAIN, "values": {"a": 4, "b": 0, "c": 0}, "changed": ["a"]}
        result = run_propagate(params)
        self.assertEqual(result, {"values": {"a": 4, "b": 4, "c": 4}})

    def test_propagate_with_delta(self):
        # delta の補正値が各ノードに足される
        params = {
            "net": CHAIN,
            "values": {"a": 1, "b": 0, "c": 0},
            "changed": ["a"],
            "delta": {"b": 10},
        }
        result = run_propagate(params)
        self.assertEqual(result["values"]["b"], 11)
        self.assertEqual(result["values"]["c"], 11)

    def test_propagate_via_ops(self):
        # OPS 経由でも同じ結果になる
        params = {"net": CHAIN, "values": {"a": 2, "b": 0, "c": 0}, "changed": ["a"]}
        self.assertEqual(OPS["utility_propagate"](params), run_propagate(params))

    def test_recompute_count(self):
        # 変化により再計算されるノード数を返す
        result = run_recompute_count({"net": CHAIN, "changed": ["a"]})
        self.assertEqual(result, {"count": 2})

    def test_recompute_count_via_ops(self):
        # OPS 経由でも件数が求まる
        params = {"net": CHAIN, "changed": ["b"]}
        self.assertEqual(OPS["utility_recompute_count"](params), {"count": 1})

    def test_params_not_dict_raises_type_error(self):
        # params が辞書でなければ TypeError
        with self.assertRaises(TypeError):
            run_propagate(["net"])
        with self.assertRaises(TypeError):
            run_recompute_count("net")

    def test_missing_key_raises_value_error(self):
        # 必須キーが無ければ ValueError（日本語メッセージ）
        with self.assertRaises(ValueError):
            run_propagate({"net": CHAIN, "values": {}})
        with self.assertRaises(ValueError):
            run_recompute_count({"net": CHAIN})

    def test_delta_not_dict_raises_type_error(self):
        # delta が辞書でなければ TypeError
        params = {
            "net": CHAIN,
            "values": {"a": 1, "b": 0, "c": 0},
            "changed": ["a"],
            "delta": [1, 2],
        }
        with self.assertRaises(TypeError):
            run_propagate(params)


if __name__ == "__main__":
    unittest.main()
