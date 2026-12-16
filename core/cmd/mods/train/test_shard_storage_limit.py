# 層の連番シャードの容量上限と削除順（shard_storage_limit）の試験（U4906）。外部接続・GPU は使わない。
# {"責務":{"module":"古い派生から選ぶこと、正本と目次のシャードを選ばないこと、不足量の返却、不正な入力の拒否を確かめる"}}
import unittest

import shard_storage_limit


# {"責務":{"_shard":"シャードの記述（dict）を作る"},"引数":{"number":"番号","bytes":"バイト数","derived":"派生なら True","in_manifest":"目次に載っていれば True"},"戻り値":{"型":"dict"}}
def _shard(number, nbytes, derived=True, in_manifest=False):
    return {"number": number, "bytes": nbytes, "derived": derived, "in_manifest": in_manifest}


# {"責務":{"ShardStorageLimitTest":"plan_eviction の試験"}}
class ShardStorageLimitTest(unittest.TestCase):
    # {"責務":{"test_evicts_oldest_derived_first":"上限を超えた分だけ、番号の小さい派生から選ぶ"}}
    def test_evicts_oldest_derived_first(self):
        shards = [_shard(3, 100), _shard(1, 100), _shard(2, 100)]
        # 派生合計 300、上限 200 → 100 bytes 解放が必要。番号 1 を選ぶ
        result = shard_storage_limit.plan_eviction(shards, 200, 0, 10**9)
        self.assertEqual(result["delete"], [1])
        self.assertEqual(result["freed_bytes"], 100)
        self.assertEqual(result["shortage_bytes"], 0)

    # {"責務":{"test_never_selects_source_or_manifest_shards":"正本と目次に載っているシャードは、必要でも選ばない"}}
    def test_never_selects_source_or_manifest_shards(self):
        shards = [
            _shard(1, 100, derived=False),              # 正本
            _shard(2, 100, derived=True, in_manifest=True),  # 目次に載っている派生
            _shard(3, 100),                             # 選んでよい派生
        ]
        result = shard_storage_limit.plan_eviction(shards, 0, 0, 10**9)
        self.assertEqual(result["delete"], [3])
        self.assertEqual(result["freed_bytes"], 100)
        # 派生合計 200（目次の派生 100 と候補 100）に対して上限 0 のため 200 必要。
        # 候補 100 だけ消せるので、目次に載る派生の 100 bytes が不足として残る
        self.assertEqual(result["shortage_bytes"], 100)

    # {"責務":{"test_reports_shortage_when_not_enough":"候補を全部選んでも足りない時は、選んだ結果と不足量を返す"}}
    def test_reports_shortage_when_not_enough(self):
        shards = [_shard(1, 50), _shard(2, 50), _shard(3, 300, derived=False)]
        # 派生合計 100 → 上限 10 で 90 必要。候補 1・2 の計 100 で足りる
        result = shard_storage_limit.plan_eviction(shards, 10, 0, 10**9)
        self.assertEqual(result["delete"], [1, 2])
        self.assertEqual(result["shortage_bytes"], 0)
        # 候補が 1 件だけで、必要量に届かない場合（目次に載る派生 300 は選べない）
        shards = [_shard(1, 50), _shard(2, 300, derived=True, in_manifest=True)]
        result = shard_storage_limit.plan_eviction(shards, 10, 0, 10**9)
        # 派生合計 350、上限 10 で 340 必要。候補は 1 件（50）だけ
        self.assertEqual(result["delete"], [1])
        self.assertEqual(result["freed_bytes"], 50)
        self.assertEqual(result["shortage_bytes"], 290)

    # {"責務":{"test_free_space_shortage_counts":"空きが下限を下回る時も、その不足量を解放量に含める"}}
    def test_free_space_shortage_counts(self):
        shards = [_shard(1, 80), _shard(2, 80)]
        # 上限は十分（派生合計 160 ≤ 1000）だが、空き 10 < 下限 100 → 90 必要
        result = shard_storage_limit.plan_eviction(shards, 1000, 100, 10)
        self.assertEqual(result["delete"], [1, 2])
        self.assertEqual(result["freed_bytes"], 160)
        self.assertEqual(result["shortage_bytes"], 0)

    # {"責務":{"test_nothing_deleted_when_within_limits":"上限と空きの条件を満たしていれば何も選ばない"}}
    def test_nothing_deleted_when_within_limits(self):
        shards = [_shard(1, 10), _shard(2, 10)]
        result = shard_storage_limit.plan_eviction(shards, 100, 5, 50)
        self.assertEqual(result, {"delete": [], "freed_bytes": 0, "shortage_bytes": 0})

    # {"責務":{"test_invalid_input_raises":"型・値・番号の重複が不正な時は ValueError になる"}}
    def test_invalid_input_raises(self):
        with self.assertRaises(ValueError):
            shard_storage_limit.plan_eviction([_shard(1, 10), _shard(1, 20)], 0, 0, 0)
        with self.assertRaises(ValueError):
            shard_storage_limit.plan_eviction([_shard(1, -5)], 0, 0, 0)
        with self.assertRaises(ValueError):
            shard_storage_limit.plan_eviction([_shard(1, 10)], -1, 0, 0)
        with self.assertRaises(ValueError):
            shard_storage_limit.plan_eviction([{"number": 1, "bytes": 1}], 0, 0, 0)


if __name__ == "__main__":
    unittest.main()
