"""assist_ops_issue_h モジュールの単体試験です。"""

import math
import unittest

from assist_ops_issue_h import OPS, run_adaptive_steps, run_entropy


class OpsRegistryTest(unittest.TestCase):
    # 対応表に 2 つの操作名が登録されている
    def test_registry_keys(self):
        self.assertEqual(
            set(OPS.keys()), {"utility_entropy", "utility_adaptive_steps"}
        )

    # 対応表の関数が実装関数と同じものである
    def test_registry_values(self):
        self.assertIs(OPS["utility_entropy"], run_entropy)
        self.assertIs(OPS["utility_adaptive_steps"], run_adaptive_steps)


class RunEntropyTest(unittest.TestCase):
    # 一様分布の結果が log(n) になる
    def test_uniform_entropy(self):
        result = run_entropy({"probs": [0.5, 0.5]})
        self.assertAlmostEqual(result["entropy"], math.log(2), places=12)

    # probs が無ければ ValueError になる
    def test_missing_probs_raises(self):
        with self.assertRaises(ValueError):
            run_entropy({})

    # params が dict でなければ TypeError になる
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run_entropy([0.5, 0.5])


class RunAdaptiveStepsTest(unittest.TestCase):
    # 省略時の既定値 1 と 8 で計算される
    def test_defaults_are_used(self):
        result = run_adaptive_steps({"uncertainty": math.log(2), "budget": 10})
        self.assertEqual(result, {"steps": 8})

    # 予算が上限として効く
    def test_budget_caps_result(self):
        result = run_adaptive_steps({"uncertainty": math.log(2), "budget": 2})
        self.assertEqual(result, {"steps": 2})

    # uncertainty か budget が無ければ ValueError になる
    def test_missing_keys_raise(self):
        with self.assertRaises(ValueError):
            run_adaptive_steps({"budget": 3})
        with self.assertRaises(ValueError):
            run_adaptive_steps({"uncertainty": 0.1})

    # params が dict でなければ TypeError になる
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run_adaptive_steps(None)


if __name__ == "__main__":
    unittest.main()
