# 層の連番シャードの読み込み順の計画（shard_stream_plan）の試験（U4907）。外部接続・GPU は使わない。
# {"責務":{"module":"読み・先読み・計算・解放の並び、先読みが 1 件までであること、連続しない番号の拒否を確かめる"}}
import unittest

import shard_stream_plan


# {"責務":{"ShardStreamPlanTest":"plan_stream_read の試験"}}
class ShardStreamPlanTest(unittest.TestCase):
    # {"責務":{"test_plan_for_three_shards":"3 件の番号で、読み・先読み・計算・解放・待機の並びが仕様どおりになる"}}
    def test_plan_for_three_shards(self):
        steps = shard_stream_plan.plan_stream_read([1, 2, 3])
        self.assertEqual(
            steps,
            [
                ("read", 1),
                ("prefetch", 2),
                ("compute", 1),
                ("release", 1),
                ("await", 2),
                ("prefetch", 3),
                ("compute", 2),
                ("release", 2),
                ("await", 3),
                ("compute", 3),
                ("release", 3),
            ],
        )

    # {"責務":{"test_prefetch_never_exceeds_one":"どの時点でも先読み中のシャードは 1 件以下である"}}
    def test_prefetch_never_exceeds_one(self):
        steps = shard_stream_plan.plan_stream_read(list(range(5, 15)))
        in_flight = set()
        for op, n in steps:
            if op == "prefetch":
                self.assertEqual(len(in_flight), 0)
                in_flight.add(n)
            elif op == "await":
                in_flight.discard(n)
            self.assertLessEqual(len(in_flight), 1)
        self.assertEqual(in_flight, set())

    # {"責務":{"test_each_shard_computed_then_released_in_order":"各番号は番号の順に 1 回ずつ計算され、計算の後に解放される"}}
    def test_each_shard_computed_then_released_in_order(self):
        numbers = [0, 1, 2, 3]
        steps = shard_stream_plan.plan_stream_read(numbers)
        computed = [n for op, n in steps if op == "compute"]
        self.assertEqual(computed, numbers)
        for n in numbers:
            i_compute = steps.index(("compute", n))
            i_release = steps.index(("release", n))
            self.assertLess(i_compute, i_release)

    # {"責務":{"test_single_and_empty":"1 件なら先読みなしで読み・計算・解放だけ、空なら空の計画を返す"}}
    def test_single_and_empty(self):
        self.assertEqual(
            shard_stream_plan.plan_stream_read([7]),
            [("read", 7), ("compute", 7), ("release", 7)],
        )
        self.assertEqual(shard_stream_plan.plan_stream_read([]), [])

    # {"責務":{"test_non_consecutive_raises":"番号が連続していなければ ValueError になる"}}
    def test_non_consecutive_raises(self):
        with self.assertRaises(ValueError):
            shard_stream_plan.plan_stream_read([1, 3])
        with self.assertRaises(ValueError):
            shard_stream_plan.plan_stream_read([2, 1])

    # {"責務":{"test_invalid_type_raises":"番号が整数でない、または list・tuple でない時は ValueError になる"}}
    def test_invalid_type_raises(self):
        with self.assertRaises(ValueError):
            shard_stream_plan.plan_stream_read([1, "2"])
        with self.assertRaises(ValueError):
            shard_stream_plan.plan_stream_read([True, 2])
        with self.assertRaises(ValueError):
            shard_stream_plan.plan_stream_read(3)


if __name__ == "__main__":
    unittest.main()
