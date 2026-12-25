"""ngram_index_plan の単体試験。

実行は core/cmd/mods/train で `python3 -m unittest test_ngram_index_plan -q` を使います。
"""

import unittest

from ngram_index_plan import (
    estimate_index_bytes,
    lookup_shard,
    plan_shards,
    validate_plan,
)


class PlanShardsTest(unittest.TestCase):
    # plan_shards の分割・型・範囲の試験

    def test_exact_division(self):
        # 全長が上限の倍数なら余りのない分割になる
        self.assertEqual(plan_shards(10, 5), [(0, 5), (5, 10)])

    def test_remainder_shard(self):
        # 余りは末尾の短い分割になる
        self.assertEqual(plan_shards(7, 3), [(0, 3), (3, 6), (6, 7)])

    def test_zero_total_returns_empty(self):
        # 全長0は空の計画になる
        self.assertEqual(plan_shards(0, 4), [])

    def test_limit_larger_than_total(self):
        # 上限が全長より大きい場合は1分割になる
        self.assertEqual(plan_shards(3, 10), [(0, 3)])

    def test_type_errors(self):
        # 整数以外と bool は TypeError
        with self.assertRaises(TypeError):
            plan_shards("10", 5)
        with self.assertRaises(TypeError):
            plan_shards(10.0, 5)
        with self.assertRaises(TypeError):
            plan_shards(True, 5)
        with self.assertRaises(TypeError):
            plan_shards(10, False)

    def test_value_errors(self):
        # 範囲外の値は ValueError
        with self.assertRaises(ValueError):
            plan_shards(-1, 5)
        with self.assertRaises(ValueError):
            plan_shards(10, 0)


class LookupShardTest(unittest.TestCase):
    # lookup_shard の境界・エラーの試験

    PLAN = [(0, 5), (5, 10)]

    def test_lookup_boundaries(self):
        # 開始位置は含み、境界の直前は前の分割になる
        self.assertEqual(lookup_shard(self.PLAN, 0), 0)
        self.assertEqual(lookup_shard(self.PLAN, 4), 0)
        self.assertEqual(lookup_shard(self.PLAN, 5), 1)
        self.assertEqual(lookup_shard(self.PLAN, 9), 1)

    def test_end_is_exclusive(self):
        # 末尾の終了位置は範囲外
        with self.assertRaises(ValueError):
            lookup_shard(self.PLAN, 10)

    def test_negative_offset(self):
        # 負のオフセットは範囲外
        with self.assertRaises(ValueError):
            lookup_shard(self.PLAN, -1)

    def test_empty_plan(self):
        # 空の計画では検索できない
        with self.assertRaises(ValueError):
            lookup_shard([], 0)

    def test_offset_type_error(self):
        # 整数以外の offset は TypeError
        with self.assertRaises(TypeError):
            lookup_shard(self.PLAN, "3")


class ValidatePlanTest(unittest.TestCase):
    # validate_plan の検査結果の試験

    def test_good_plan(self):
        # 連続した正しい計画は問題なし
        self.assertEqual(validate_plan([(0, 5), (5, 10)]), [])

    def test_gap(self):
        # 範囲の間に隙間がある
        messages = validate_plan([(0, 5), (6, 10)])
        self.assertTrue(any("隙間" in m for m in messages))

    def test_overlap(self):
        # 範囲が重複している
        messages = validate_plan([(0, 6), (5, 10)])
        self.assertTrue(any("重複" in m for m in messages))

    def test_bad_range(self):
        # 開始が終了以上の範囲
        messages = validate_plan([(0, 5), (5, 5)])
        self.assertTrue(any("開始" in m for m in messages))

    def test_first_range_must_start_at_zero(self):
        # 先頭が0で始まらない場合は隙間として報告される
        messages = validate_plan([(1, 5)])
        self.assertTrue(any("隙間" in m for m in messages))

    def test_non_list(self):
        # リスト以外は問題として返す
        messages = validate_plan((0, 5))
        self.assertEqual(len(messages), 1)
        self.assertIn("リスト", messages[0])

    def test_empty_plan_message(self):
        # 空の計画も問題として返す
        messages = validate_plan([])
        self.assertEqual(len(messages), 1)
        self.assertIn("空", messages[0])


class EstimateIndexBytesTest(unittest.TestCase):
    # estimate_index_bytes の計算・型・値の試験

    def test_basic_estimate(self):
        # 10件 × 8バイト × 1.5 = 120
        self.assertEqual(estimate_index_bytes(10, 8, 0.5), 120)

    def test_zero_entries(self):
        # 件数0は0バイト
        self.assertEqual(estimate_index_bytes(0, 8, 0.5), 0)

    def test_zero_overhead(self):
        # オーバーヘッド0は件数×バイト数
        self.assertEqual(estimate_index_bytes(4, 3, 0), 12)

    def test_result_is_int(self):
        # 戻り値は整数型
        self.assertIsInstance(estimate_index_bytes(1, 1, 0.25), int)

    def test_type_errors(self):
        # 型が不正な引数は TypeError
        with self.assertRaises(TypeError):
            estimate_index_bytes("1", 8, 0)
        with self.assertRaises(TypeError):
            estimate_index_bytes(True, 8, 0)
        with self.assertRaises(TypeError):
            estimate_index_bytes(1, 8.0, 0)
        with self.assertRaises(TypeError):
            estimate_index_bytes(1, 8, "0.5")

    def test_value_errors(self):
        # 範囲外や非有限の値は ValueError
        with self.assertRaises(ValueError):
            estimate_index_bytes(-1, 8, 0)
        with self.assertRaises(ValueError):
            estimate_index_bytes(1, 0, 0)
        with self.assertRaises(ValueError):
            estimate_index_bytes(1, 8, -0.1)
        with self.assertRaises(ValueError):
            estimate_index_bytes(1, 8, float("nan"))
        with self.assertRaises(ValueError):
            estimate_index_bytes(1, 8, float("inf"))


if __name__ == "__main__":
    unittest.main()
