"""Issue #169 の配信 op の登録と、入力の検査を確かめる試験です。"""

import unittest

import assist_ops_issue_l as ops


class AssistOpsIssueLTest(unittest.TestCase):
    # {"責務": "assist_ops_issue_l の配信 op が登録され、入力の誤りを正しく返すことを確かめる", "処理": ["OPS の鍵を検査する", "正常な入力の結果を検査する", "不正な入力の例外を検査する"], "引数": {}, "戻り値": "なし", "副作用": "なし", "エラー": "失敗時は unittest の失敗", "補足": "学習の状態には触れない"}

    def test_two_ops_registered(self):
        # 二つの op 名が OPS に登録されていることを確かめる
        self.assertEqual(set(ops.OPS), {"utility_strategy", "utility_cache_rate"})

    def test_strategy_op_returns_strategy_and_seconds(self):
        # 戦略の op が戦略名と秒数を返すことを確かめる
        result = ops.OPS["utility_strategy"]({
            "bytes_needed": 1000,
            "ram_budget_bytes": 100,
            "recompute_seconds_per_byte": 0.5,
            "disk_seconds_per_byte": 2.0,
        })
        self.assertEqual(result["strategy"], "recompute")
        self.assertAlmostEqual(result["seconds"], 500.0)

    def test_strategy_op_keep_has_zero_seconds(self):
        # RAM に収まる場合は keep と 0 秒が返ることを確かめる
        result = ops.run_strategy({
            "bytes_needed": 10,
            "ram_budget_bytes": 100,
            "recompute_seconds_per_byte": 0.5,
            "disk_seconds_per_byte": 2.0,
        })
        self.assertEqual(result, {"strategy": "keep", "seconds": 0.0})

    def test_cache_rate_op_returns_rate(self):
        # キャッシュの op が命中率を返すことを確かめる
        self.assertEqual(ops.OPS["utility_cache_rate"]({"hits": 1, "lookups": 4}), {"rate": 0.25})

    def test_non_dict_params_raise_type_error(self):
        # 辞書でない入力が TypeError になることを確かめる
        for key in ops.OPS:
            with self.assertRaises(TypeError):
                ops.OPS[key]([1, 2])

    def test_missing_key_raises_japanese_value_error(self):
        # 鍵が不足すると日本語の ValueError になることを確かめる
        with self.assertRaises(ValueError) as caught:
            ops.run_cache_rate({"hits": 1})
        self.assertIn("lookups", str(caught.exception))

    def test_invalid_value_propagates_value_error(self):
        # 値の誤り（参照数 0）が ValueError として返ることを確かめる
        with self.assertRaises(ValueError):
            ops.run_cache_rate({"hits": 0, "lookups": 0})


if __name__ == "__main__":
    unittest.main()
