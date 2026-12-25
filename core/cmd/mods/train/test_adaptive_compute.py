"""adaptive_compute モジュールの単体試験です。"""

import math
import unittest

from adaptive_compute import (
    choose_steps,
    compute_saved,
    entropy,
    run_adaptive,
    should_stop,
)


class EntropyTest(unittest.TestCase):
    # 一様分布のエントロピーは log(n) に一致する
    def test_uniform_distribution_equals_log_n(self):
        self.assertAlmostEqual(entropy([0.25] * 4), math.log(4), places=12)

    # one-hot 分布のエントロピーは 0 になる
    def test_one_hot_distribution_is_zero(self):
        self.assertEqual(entropy([0.0, 1.0, 0.0]), 0.0)

    # 0 の項は寄与せず、非負の結果を返す
    def test_zero_terms_are_ignored(self):
        value = entropy([0.5, 0.5, 0.0])
        self.assertAlmostEqual(value, math.log(2), places=12)
        self.assertGreaterEqual(value, 0.0)

    # 空リストは ValueError になる
    def test_empty_list_raises(self):
        with self.assertRaises(ValueError):
            entropy([])

    # 総和が 1 から外れると ValueError になる
    def test_sum_not_one_raises(self):
        with self.assertRaises(ValueError):
            entropy([0.2, 0.2])

    # 範囲外の要素は ValueError になる
    def test_out_of_range_element_raises(self):
        with self.assertRaises(ValueError):
            entropy([1.5, -0.5])

    # bool の要素は拒否される
    def test_bool_element_is_rejected(self):
        with self.assertRaises(ValueError):
            entropy([True, False])


class ChooseStepsTest(unittest.TestCase):
    # 不確実性 0 は最小ステップ数になる
    def test_zero_uncertainty_gives_min_steps(self):
        self.assertEqual(choose_steps(0.0, budget=10, min_steps=2, max_steps=8), 2)

    # 不確実性が上限以上なら最大ステップ数になる
    def test_max_uncertainty_gives_max_steps(self):
        self.assertEqual(choose_steps(math.log(2), budget=10), 8)
        self.assertEqual(choose_steps(100.0, budget=10), 8)

    # 予算が上限として効く
    def test_budget_caps_steps(self):
        self.assertEqual(choose_steps(math.log(2), budget=3), 3)

    # 予算が最小ステップ数より小さい時は予算に合わせる
    def test_budget_below_min_steps_caps_to_budget(self):
        self.assertEqual(choose_steps(0.0, budget=1, min_steps=4), 1)

    # 分類候補数に応じて正規化の上限が変わる
    def test_num_classes_changes_scale(self):
        self.assertEqual(choose_steps(math.log(4), budget=10, num_classes=4), 8)
        self.assertLess(choose_steps(math.log(4), budget=10, num_classes=8), 8)

    # bool の予算は拒否される
    def test_bool_budget_is_rejected(self):
        with self.assertRaises(ValueError):
            choose_steps(0.1, budget=True)

    # 負の不確実性は拒否される
    def test_negative_uncertainty_is_rejected(self):
        with self.assertRaises(ValueError):
            choose_steps(-0.1, budget=3)

    # max_steps が min_steps より小さい時は拒否される
    def test_max_below_min_is_rejected(self):
        with self.assertRaises(ValueError):
            choose_steps(0.1, budget=3, min_steps=5, max_steps=2)


class ShouldStopTest(unittest.TestCase):
    # 信頼度が閾値以上なら停止する
    def test_stops_at_or_above_threshold(self):
        self.assertTrue(should_stop(0.9, 0.9))
        self.assertTrue(should_stop(0.95, 0.9))

    # 信頼度が閾値未満なら停止しない
    def test_does_not_stop_below_threshold(self):
        self.assertFalse(should_stop(0.5, 0.9))

    # 範囲外の値は ValueError になる
    def test_out_of_range_raises(self):
        with self.assertRaises(ValueError):
            should_stop(1.1, 0.5)
        with self.assertRaises(ValueError):
            should_stop(0.5, -0.1)


class RunAdaptiveTest(unittest.TestCase):
    # 閾値に達した時点で早期に停止する
    def test_early_stop(self):
        calls = []

        def step_fn(x, index):
            calls.append(index)
            return ("out%d" % index, 0.2 * (index + 1))

        result = run_adaptive(step_fn, "x", max_steps=10, threshold=0.6)
        self.assertEqual(result["steps_used"], 3)
        self.assertEqual(result["output"], "out2")
        self.assertAlmostEqual(result["confidence"], 0.6)
        self.assertEqual(calls, [0, 1, 2])

    # 閾値に達しなければ max_steps まで実行する
    def test_full_run_without_reaching_threshold(self):
        def step_fn(x, index):
            return (x + str(index), 0.1)

        result = run_adaptive(step_fn, "a", max_steps=4, threshold=0.9)
        self.assertEqual(result["steps_used"], 4)
        self.assertEqual(result["output"], "a3")

    # step_index は 0 から順に渡される
    def test_step_index_is_passed_in_order(self):
        seen = []

        def step_fn(x, index):
            seen.append((x, index))
            return (None, 0.0)

        run_adaptive(step_fn, "in", max_steps=2, threshold=1.0)
        self.assertEqual(seen, [("in", 0), ("in", 1)])

    # 戻り値が 2 要素でなければ ValueError になる
    def test_bad_step_return_raises(self):
        with self.assertRaises(ValueError):
            run_adaptive(lambda x, i: 0.5, "x", max_steps=2, threshold=0.5)

    # max_steps が 0 以下なら ValueError になる
    def test_non_positive_max_steps_raises(self):
        with self.assertRaises(ValueError):
            run_adaptive(lambda x, i: (None, 1.0), "x", max_steps=0, threshold=0.5)


class ComputeSavedTest(unittest.TestCase):
    # 全ステップ実行なら節約は 0 になる
    def test_full_run_saves_nothing(self):
        self.assertEqual(compute_saved(8, 8), 0.0)

    # 一部だけ実行すれば比率どおり節約される
    def test_partial_run_saves_ratio(self):
        self.assertAlmostEqual(compute_saved(2, 8), 0.75)

    # steps_used が max_steps を超えると ValueError になる
    def test_steps_over_max_raises(self):
        with self.assertRaises(ValueError):
            compute_saved(9, 8)

    # steps_used が 0 以下だと ValueError になる
    def test_zero_steps_raises(self):
        with self.assertRaises(ValueError):
            compute_saved(0, 8)


if __name__ == "__main__":
    unittest.main()
