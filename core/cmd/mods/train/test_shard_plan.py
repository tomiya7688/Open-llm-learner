# shard_plan（U4901）の試験。標準ライブラリの unittest だけを使う。外部接続・GPU は使わない。
# {"責務":{"module":"連番の付け方、上限での分割、入力の検査を試験する"}}
import unittest

from shard_plan import plan_shards


class PlanShardsTest(unittest.TestCase):
    # {"責務":{"PlanShardsTest":"plan_shards の番号付けと分割、拒否する入力を試験する"}}

    # 試験名: sequential_numbers_follow_inference_order
    def test_sequential_numbers_follow_inference_order(self):
        # 通り道の順に 00001 から連番が振られ、ファイル名は拡張子付きになる
        plan = plan_shards([("embed", 100), ("layer0", 200), ("head", 50)])
        self.assertEqual([p["number"] for p in plan], ["00001", "00002", "00003"])
        self.assertEqual([p["layer"] for p in plan], ["embed", "layer0", "head"])
        self.assertEqual(plan[0]["filename"], "00001.safetensors")

    # 試験名: oversized_layer_is_split_into_equal_parts
    def test_oversized_layer_is_split_into_equal_parts(self):
        # 上限 40 に対して 100 バイトの層は 3 部分に分かれ、合計は 100 のまま、どれも上限以下になる
        plan = plan_shards([("big", 100), ("small", 10)], max_bytes=40)
        sizes = [p["bytes"] for p in plan if p["layer"] == "big"]
        self.assertEqual(sizes, [34, 33, 33])
        self.assertEqual(sum(sizes), 100)
        self.assertTrue(all(s <= 40 for s in sizes))
        # 分けた後も番号は通し番号のまま続く
        self.assertEqual([p["number"] for p in plan], ["00001", "00002", "00003", "00004"])
        self.assertEqual({p["parts"] for p in plan if p["layer"] == "big"}, {3})

    # 試験名: no_max_keeps_one_shard_per_layer
    def test_no_max_keeps_one_shard_per_layer(self):
        # 上限を指定しなければ、大きな層でも 1 層 1 シャードのまま
        plan = plan_shards([("huge", 10 ** 12)])
        self.assertEqual(len(plan), 1)
        self.assertEqual(plan[0]["bytes"], 10 ** 12)
        self.assertEqual(plan[0]["part"], 1)

    # 試験名: invalid_inputs_raise_value_error
    def test_invalid_inputs_raise_value_error(self):
        # 空の列、重複名、負のバイト数、0 以下の上限は、どれも ValueError になる
        with self.assertRaises(ValueError):
            plan_shards([])
        with self.assertRaises(ValueError):
            plan_shards([("a", 1), ("a", 2)])
        with self.assertRaises(ValueError):
            plan_shards([("a", -1)])
        with self.assertRaises(ValueError):
            plan_shards([("a", 1)], max_bytes=0)
        with self.assertRaises(ValueError):
            plan_shards([("a", True)])

    # 試験名: zero_byte_layer_gets_one_shard
    def test_zero_byte_layer_gets_one_shard(self):
        # 0 バイトの層も 1 シャードとして番号を持つ（欠番を作らない）
        plan = plan_shards([("empty", 0), ("next", 5)], max_bytes=3)
        self.assertEqual([p["bytes"] for p in plan], [0, 3, 2])
        self.assertEqual([p["number"] for p in plan], ["00001", "00002", "00003"])


if __name__ == "__main__":
    unittest.main()
