"""issue138_share モジュールの単体試験です。"""

import unittest

from issue138_share import (
    early_exit_steps,
    iter_flops,
    memory_saving_ratio,
    shared_param_count,
    unroll_schedule,
)


class SharedParamCountTest(unittest.TestCase):
    # 層数に関係なく、ブロック数だけでパラメータ数が決まる
    def test_depends_only_on_unique_blocks(self):
        self.assertEqual(shared_param_count(24, 4), 4)
        self.assertEqual(shared_param_count(100, 4), 4)

    # 1 ブロックあたりのパラメータ数を掛けた値になる
    def test_params_per_block_multiplies(self):
        self.assertEqual(shared_param_count(12, 3, 1000), 3000)

    # bool は int として扱わず拒否する
    def test_bool_rejected(self):
        with self.assertRaises(ValueError):
            shared_param_count(True, 1)
        with self.assertRaises(ValueError):
            shared_param_count(4, False)

    # 下限 1 未満の値は拒否する
    def test_zero_rejected(self):
        with self.assertRaises(ValueError):
            shared_param_count(0, 1)
        with self.assertRaises(ValueError):
            shared_param_count(4, 1, 0)


class UnrollScheduleTest(unittest.TestCase):
    # 循環再利用により 0,1,2,0,1,2 の並びになる
    def test_cyclic_reuse(self):
        self.assertEqual(unroll_schedule(6, 3), [0, 1, 2, 0, 1, 2])

    # 結果の長さは層数と一致する
    def test_length_equals_layers(self):
        self.assertEqual(len(unroll_schedule(7, 3)), 7)

    # 層数と同じ数のブロックなら恒等写像になる
    def test_identity_when_blocks_equal_layers(self):
        self.assertEqual(unroll_schedule(4, 4), [0, 1, 2, 3])

    # 不正な値は拒否する
    def test_invalid_rejected(self):
        with self.assertRaises(ValueError):
            unroll_schedule(3, 0)
        with self.assertRaises(ValueError):
            unroll_schedule(3.0, 1)


class IterFlopsTest(unittest.TestCase):
    # 反復回数と演算量の積を返す
    def test_product(self):
        self.assertEqual(iter_flops(5, 100), 500)

    # 0 は許容され、結果は 0 になる
    def test_zero_allowed(self):
        self.assertEqual(iter_flops(0, 100), 0)

    # 負の値と bool は拒否する
    def test_negative_and_bool_rejected(self):
        with self.assertRaises(ValueError):
            iter_flops(-1, 10)
        with self.assertRaises(ValueError):
            iter_flops(3, True)


class EarlyExitStepsTest(unittest.TestCase):
    # 最初に閾値へ達した位置の 1 始まりの番号を返す
    def test_first_hit(self):
        self.assertEqual(early_exit_steps([0.2, 0.6, 0.9], 0.5), 2)

    # 閾値ちょうどの値も達したとみなす
    def test_equal_to_threshold_counts(self):
        self.assertEqual(early_exit_steps([0.1, 0.5], 0.5), 2)

    # 一度も達しなければ全反復数を返す
    def test_never_reached_returns_length(self):
        self.assertEqual(early_exit_steps([0.1, 0.2, 0.3], 0.9), 3)

    # 最初の要素で達した時は 1 を返す
    def test_first_element(self):
        self.assertEqual(early_exit_steps([0.99], 0.5), 1)

    # 空のリストは拒否する
    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            early_exit_steps([], 0.5)

    # 信頼度が [0, 1] の外なら拒否する
    def test_confidence_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            early_exit_steps([0.5, 1.2], 0.5)

    # 閾値が [0, 1] の外なら拒否する
    def test_threshold_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            early_exit_steps([0.5], -0.1)

    # NaN は範囲外として拒否する
    def test_nan_rejected(self):
        with self.assertRaises(ValueError):
            early_exit_steps([float("nan")], 0.5)


class MemorySavingRatioTest(unittest.TestCase):
    # 1 - 2/8 = 0.75 を返す
    def test_typical_value(self):
        self.assertEqual(memory_saving_ratio(8, 2), 0.75)

    # 同数なら削減はゼロになる
    def test_no_saving_when_equal(self):
        self.assertEqual(memory_saving_ratio(4, 4), 0.0)

    # 小数点以下 4 桁に丸める
    def test_rounded_to_four_digits(self):
        self.assertEqual(memory_saving_ratio(3, 1), 0.6667)

    # ブロック数が層数を超えると拒否する
    def test_unique_greater_than_layers_rejected(self):
        with self.assertRaises(ValueError):
            memory_saving_ratio(2, 3)

    # 丸めで 1.0 になる極端な場合は拒否する
    def test_rounds_to_one_rejected(self):
        with self.assertRaises(ValueError):
            memory_saving_ratio(100000, 1)


if __name__ == "__main__":
    unittest.main()
