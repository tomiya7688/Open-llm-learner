# assist_ops_issue_a の 3 操作（因果性検査・ハードウェア判定・資源契約）の試験
# 正常系・型エラー・欠落キーの ValueError を確かめる
import unittest

import assist_ops_issue_a as ops


# {"責務":"3 操作の正常系・異常系を確かめる試験","処理":["各操作の正常な値を検証する","dict 以外の TypeError を検証する","欠落キーの ValueError を検証する"],"引数":{},"戻り値":"なし（unittest の結果で合否を示す）","エラー":"期待と異なる場合は unittest の失敗として報告する"}
class AssistOpsIssueATest(unittest.TestCase):

    # 上三角が全て0の行列は因果的として True を返す
    def test_causal_check_causal_matrix_is_true(self):
        out = ops.run_causal_check({"matrix": [[1, 0], [1, 1]]})
        self.assertEqual(out, {"result": True})

    # 上三角に非0が残る行列は False を返す
    def test_causal_check_non_causal_matrix_is_false(self):
        out = ops.run_causal_check({"matrix": [[1, 1], [0, 1]]})
        self.assertEqual(out, {"result": False})

    # params が dict でなければ TypeError にする
    def test_causal_check_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            ops.run_causal_check([[1]])

    # matrix が無ければ ValueError にする
    def test_causal_check_missing_matrix_raises_value_error(self):
        with self.assertRaises(ValueError):
            ops.run_causal_check({})

    # RAM 16 GB・SSD 100 GB は区分 medium・保持方式 in_memory になる
    def test_hw_profile_medium_in_memory(self):
        out = ops.run_hw_profile({"profile": {"ram_gb": 16, "ssd_gb": 100, "cpu_cores": 8}})
        self.assertEqual(out["tier"], "medium")
        self.assertEqual(out["storage_mode"], "in_memory")
        self.assertIn("区分: medium", out["description"])

    # RAM 4 GB・SSD 100 GB は区分 small・保持方式 ssd_streaming になる
    def test_hw_profile_small_ssd_streaming(self):
        out = ops.run_hw_profile({"profile": {"ram_gb": 4, "ssd_gb": 100}})
        self.assertEqual(out["tier"], "small")
        self.assertEqual(out["storage_mode"], "ssd_streaming")

    # params が dict でなければ TypeError にする
    def test_hw_profile_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            ops.run_hw_profile("profile")

    # profile が無ければ ValueError にする
    def test_hw_profile_missing_profile_raises_value_error(self):
        with self.assertRaises(ValueError):
            ops.run_hw_profile({"other": 1})

    # 契約内の計測値は違反が空で、点数は 1.0 になる
    def test_resource_budget_within_contract(self):
        params = {
            "contract": {"max_seconds": 10, "max_memory_gb": 8, "min_accuracy": 0.9},
            "measured": {"seconds": 5, "memory_gb": 4, "accuracy": 0.95},
        }
        out = ops.run_resource_budget(params)
        self.assertEqual(out["violations"], [])
        self.assertEqual(out["score"], 1.0)

    # 時間だけ超過した計測値は違反が 1 件で、点数は時間の超過率を反映する
    def test_resource_budget_time_over(self):
        params = {
            "contract": {"max_seconds": 10, "max_memory_gb": 8, "min_accuracy": 0.9},
            "measured": {"seconds": 20, "memory_gb": 4, "accuracy": 0.95},
        }
        out = ops.run_resource_budget(params)
        self.assertEqual(len(out["violations"]), 1)
        self.assertIn("時間", out["violations"][0])
        self.assertAlmostEqual(out["score"], 0.5 * (0.95 / 0.9), places=6)

    # 精度だけ下限未満の計測値は精度の違反を 1 件返す
    def test_resource_budget_accuracy_under(self):
        params = {
            "contract": {"max_seconds": 10, "max_memory_gb": 8, "min_accuracy": 0.9},
            "measured": {"seconds": 5, "memory_gb": 4, "accuracy": 0.8},
        }
        out = ops.run_resource_budget(params)
        self.assertEqual(len(out["violations"]), 1)
        self.assertIn("精度", out["violations"][0])
        self.assertAlmostEqual(out["score"], 0.8 / 0.9, places=6)

    # params が dict でなければ TypeError にする
    def test_resource_budget_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            ops.run_resource_budget(None)

    # measured が無ければ ValueError にする
    def test_resource_budget_missing_measured_raises_value_error(self):
        with self.assertRaises(ValueError):
            ops.run_resource_budget(
                {"contract": {"max_seconds": 10, "max_memory_gb": 8, "min_accuracy": 0.9}}
            )

    # 契約の項目が欠けていれば ValueError にする
    def test_resource_budget_missing_contract_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            ops.run_resource_budget(
                {
                    "contract": {"max_seconds": 10, "max_memory_gb": 8},
                    "measured": {"seconds": 5, "memory_gb": 4, "accuracy": 0.95},
                }
            )

    # 操作名の対応表が 3 操作を全て持つ
    def test_ops_table_has_three_operations(self):
        self.assertEqual(
            set(ops.OPS),
            {"utility_causal_check", "utility_hw_profile", "utility_resource_budget"},
        )


if __name__ == "__main__":
    unittest.main()
