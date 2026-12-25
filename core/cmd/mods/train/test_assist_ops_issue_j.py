"""assist_ops_issue_j モジュールの単体試験です。"""

import unittest

from assist_ops_issue_j import OPS, run_early_exit, run_weight_share


class OpsRegistryTest(unittest.TestCase):
    # 対応表に 2 つの操作名が登録されている
    def test_registry_keys(self):
        self.assertEqual(
            set(OPS.keys()), {"utility_weight_share", "utility_early_exit"}
        )

    # 対応表の関数が実装関数と同じものである
    def test_registry_values(self):
        self.assertIs(OPS["utility_weight_share"], run_weight_share)
        self.assertIs(OPS["utility_early_exit"], run_early_exit)


class RunWeightShareTest(unittest.TestCase):
    # パラメータ数・対応表・削減率を 1 つの dict で返す
    def test_result_fields(self):
        result = run_weight_share({"layers": 6, "unique_blocks": 3})
        self.assertEqual(result["params"], 3)
        self.assertEqual(result["schedule"], [0, 1, 2, 0, 1, 2])
        self.assertEqual(result["saving"], 0.5)

    # params_per_block を指定するとパラメータ数に反映される
    def test_params_per_block_option(self):
        result = run_weight_share(
            {"layers": 6, "unique_blocks": 3, "params_per_block": 10}
        )
        self.assertEqual(result["params"], 30)

    # 必要なキーが無い時は日本語の ValueError になる
    def test_missing_key_rejected(self):
        with self.assertRaises(ValueError):
            run_weight_share({"layers": 6})

    # params が dict でない時は TypeError になる
    def test_non_dict_rejected(self):
        with self.assertRaises(TypeError):
            run_weight_share([6, 3])


class RunEarlyExitTest(unittest.TestCase):
    # 閾値に達した反復数を steps として返す
    def test_steps_result(self):
        self.assertEqual(
            run_early_exit({"confidences": [0.1, 0.8], "threshold": 0.5}),
            {"steps": 2},
        )

    # 閾値に達しない時は全反復数を返す
    def test_never_reached(self):
        self.assertEqual(
            run_early_exit({"confidences": [0.1, 0.2], "threshold": 0.9}),
            {"steps": 2},
        )

    # 必要なキーが無い時は日本語の ValueError になる
    def test_missing_key_rejected(self):
        with self.assertRaises(ValueError):
            run_early_exit({"confidences": [0.1]})

    # params が dict でない時は TypeError になる
    def test_non_dict_rejected(self):
        with self.assertRaises(TypeError):
            run_early_exit(None)


if __name__ == "__main__":
    unittest.main()
