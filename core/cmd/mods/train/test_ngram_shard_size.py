"""ngram_shard_size の単体試験。

実行は core/cmd/mods/train で `python3 -m unittest test_ngram_shard_size -q` を使います。
"""

import unittest

from ngram_shard_size import propose_shard_size

TEN = list(range(1, 11))


class ProposeShardSizeTest(unittest.TestCase):
    # propose_shard_size の分位点・クランプ・中央値・型と範囲の試験

    def test_median_of_two_candidates_takes_lower(self):
        # 候補が偶数個なら小さい方の中央値を取る
        result = propose_shard_size(TEN, 1, 100, [0.5, 0.9])
        self.assertEqual(result, {"size": 5, "candidates": [5, 9]})

    def test_odd_candidates_median(self):
        # 候補が奇数個なら中央の値を取る
        result = propose_shard_size(TEN, 1, 100, [0.1, 0.5, 0.9])
        self.assertEqual(result["candidates"], [1, 5, 9])
        self.assertEqual(result["size"], 5)

    def test_nearest_rank_uses_ceiling(self):
        # 0.25 × 10 = 2.5 は順位 3 に切り上げる
        result = propose_shard_size(TEN, 1, 100, [0.25])
        self.assertEqual(result["candidates"], [3])

    def test_float_error_does_not_shift_rank(self):
        # 0.3 × 10 は浮動小数で 3.0000000000000004 だが、順位は 3 のまま
        result = propose_shard_size(TEN, 1, 100, [0.3])
        self.assertEqual(result["candidates"], [3])

    def test_quantile_one_is_maximum(self):
        # 分位点 1 は最大の長さになる
        result = propose_shard_size(TEN, 1, 100, [1.0])
        self.assertEqual(result, {"size": 10, "candidates": [10]})

    def test_integer_quantile_one_accepted(self):
        # 整数の 1 も分位点として受け付ける
        result = propose_shard_size(TEN, 1, 100, [1])
        self.assertEqual(result["candidates"], [10])

    def test_unsorted_lengths_are_sorted_first(self):
        # 入力の順序に関係なく昇順で分位点を求める
        result = propose_shard_size([30, 10, 20], 1, 100, [0.5])
        self.assertEqual(result["candidates"], [20])

    def test_candidates_clamped_to_bounds(self):
        # 候補は下限と上限の範囲に収まる
        result = propose_shard_size([100, 200, 300], 150, 250, [0.1, 1.0])
        self.assertEqual(result, {"size": 150, "candidates": [150, 250]})

    def test_quantile_order_is_kept(self):
        # 候補は与えた分位点の順序を保つ
        result = propose_shard_size(TEN, 1, 100, [0.9, 0.1])
        self.assertEqual(result["candidates"], [9, 1])
        self.assertEqual(result["size"], 1)

    def test_single_length(self):
        # 長さが1件なら、その値が候補と大きさになる
        result = propose_shard_size([7], 1, 100, [1.0])
        self.assertEqual(result, {"size": 7, "candidates": [7]})

    def test_lower_equals_upper(self):
        # 下限と上限が同じなら候補は必ずその値になる
        result = propose_shard_size([5, 6], 4, 4, [0.5, 1.0])
        self.assertEqual(result, {"size": 4, "candidates": [4, 4]})

    def test_empty_lengths_rejected(self):
        # 長さが空なら ValueError
        with self.assertRaises(ValueError):
            propose_shard_size([], 1, 10, [0.5])

    def test_non_positive_length_rejected(self):
        # 0 以下の長さは ValueError
        with self.assertRaises(ValueError):
            propose_shard_size([3, 0], 1, 10, [0.5])

    def test_bool_length_rejected(self):
        # bool は整数の長さとして扱わず TypeError
        with self.assertRaises(TypeError):
            propose_shard_size([True, 2], 1, 10, [0.5])

    def test_non_list_lengths_rejected(self):
        # タプルは受け付けず TypeError
        with self.assertRaises(TypeError):
            propose_shard_size((1, 2), 1, 10, [0.5])

    def test_lower_below_one_rejected(self):
        # 下限が 1 未満なら ValueError
        with self.assertRaises(ValueError):
            propose_shard_size(TEN, 0, 10, [0.5])

    def test_lower_above_upper_rejected(self):
        # 下限が上限より大きければ ValueError
        with self.assertRaises(ValueError):
            propose_shard_size(TEN, 20, 10, [0.5])

    def test_bool_bound_rejected(self):
        # bool の上限は TypeError
        with self.assertRaises(TypeError):
            propose_shard_size(TEN, 1, True, [0.5])

    def test_empty_quantiles_rejected(self):
        # 分位点が空なら ValueError
        with self.assertRaises(ValueError):
            propose_shard_size(TEN, 1, 10, [])

    def test_zero_quantile_rejected(self):
        # 分位点 0 は (0, 1] の外なので ValueError
        with self.assertRaises(ValueError):
            propose_shard_size(TEN, 1, 10, [0.0])

    def test_quantile_above_one_rejected(self):
        # 1 を超える分位点は ValueError
        with self.assertRaises(ValueError):
            propose_shard_size(TEN, 1, 10, [1.5])

    def test_nan_quantile_rejected(self):
        # NaN の分位点は ValueError
        with self.assertRaises(ValueError):
            propose_shard_size(TEN, 1, 10, [float("nan")])

    def test_string_quantile_rejected(self):
        # 文字列の分位点は TypeError
        with self.assertRaises(TypeError):
            propose_shard_size(TEN, 1, 10, ["0.5"])

    def test_bool_quantile_rejected(self):
        # bool の分位点は TypeError
        with self.assertRaises(TypeError):
            propose_shard_size(TEN, 1, 10, [True])


if __name__ == "__main__":
    unittest.main()
