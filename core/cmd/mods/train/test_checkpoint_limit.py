#!/usr/bin/env python3
# チェックポイントの件数と容量の上限（checkpoint_limit.select_checkpoints）の試験。最良の印の保持、新しい順の選択、容量の境界、各拒否条件を確かめる。
# {"責務":{"CheckpointLimitTest":"残す・削る選択が設計どおりであることと、不正な入力が ValueError になることを確かめる"}}
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkpoint_limit  # noqa: E402


# 試験用の保存の項目を作る短い関数
def item(name, order, size=1, best=False):
    return {"name": name, "order": order, "bytes": size, "best": best}


class CheckpointLimitTest(unittest.TestCase):
    # {"責務":{"test_keeps_newest_within_count":"件数の上限の内で、新しい順に残すことを確かめる"}}
    def test_keeps_newest_within_count(self):
        items = [item("a", 1), item("b", 2), item("c", 3), item("d", 4)]
        result = checkpoint_limit.select_checkpoints(items, 2, 100)
        self.assertEqual(result["keep"], ["c", "d"])
        self.assertEqual(result["drop"], ["a", "b"])

    # {"責務":{"test_best_always_kept":"最良の印のものは、上限を超えても必ず残すことを確かめる"}}
    def test_best_always_kept(self):
        items = [item("old-best", 1, best=True), item("b", 2), item("c", 3)]
        result = checkpoint_limit.select_checkpoints(items, 1, 100)
        self.assertEqual(result["keep"], ["old-best"])
        self.assertEqual(result["drop"], ["b", "c"])

    # {"責務":{"test_bytes_skip_large_and_fill":"容量の上限では、収まらない新しいものを飛ばし、収まる古いものを残すことを確かめる"}}
    def test_bytes_skip_large_and_fill(self):
        items = [item("a", 1, size=10), item("b", 2, size=2), item("c", 3, size=5)]
        # c(5) を残すと 5 、b(2) を足すと 7、a(10) は 17 で超えるので飛ばす
        result = checkpoint_limit.select_checkpoints(items, 5, 8)
        self.assertEqual(result["keep"], ["b", "c"])
        self.assertEqual(result["drop"], ["a"])

    # {"責務":{"test_output_in_order_ascending":"残す名前と削る名前が、入力の order の昇順で返ることを確かめる"}}
    def test_output_in_order_ascending(self):
        items = [item("z", 30), item("x", 10), item("y", 20)]
        result = checkpoint_limit.select_checkpoints(items, 2, 100)
        self.assertEqual(result["keep"], ["y", "z"])
        self.assertEqual(result["drop"], ["x"])

    # {"責務":{"test_bytes_boundary_equal_allowed":"合計容量がちょうど上限に等しいときは残すことを確かめる"}}
    def test_bytes_boundary_equal_allowed(self):
        items = [item("a", 1, size=4), item("b", 2, size=6)]
        result = checkpoint_limit.select_checkpoints(items, 5, 10)
        self.assertEqual(result["keep"], ["a", "b"])
        self.assertEqual(result["drop"], [])

    # {"責務":{"test_zero_bytes_limit_keeps_only_empty":"容量の上限が 0 のとき、0 バイトのものだけ残すことを確かめる"}}
    def test_zero_bytes_limit_keeps_only_empty(self):
        items = [item("a", 1, size=0), item("b", 2, size=1), item("c", 3, size=0)]
        result = checkpoint_limit.select_checkpoints(items, 5, 0)
        self.assertEqual(result["keep"], ["a", "c"])
        self.assertEqual(result["drop"], ["b"])

    # {"責務":{"test_empty_items":"保存が無いとき、両方の列が空で返ることを確かめる"}}
    def test_empty_items(self):
        result = checkpoint_limit.select_checkpoints([], 1, 0)
        self.assertEqual(result, {"keep": [], "drop": []})

    # {"責務":{"test_rejects_negative_bytes_limit":"容量の上限が負のとき ValueError になることを確かめる"}}
    def test_rejects_negative_bytes_limit(self):
        with self.assertRaises(ValueError):
            checkpoint_limit.select_checkpoints([item("a", 1)], 1, -1)

    # {"責務":{"test_rejects_count_below_one":"件数の上限が 0 以下のとき ValueError になることを確かめる"}}
    def test_rejects_count_below_one(self):
        with self.assertRaises(ValueError):
            checkpoint_limit.select_checkpoints([item("a", 1)], 0, 10)
        with self.assertRaises(ValueError):
            checkpoint_limit.select_checkpoints([item("a", 1)], -3, 10)

    # {"責務":{"test_rejects_nan_and_inf_bytes":"容量が NaN や無限大のとき ValueError になることを確かめる"}}
    def test_rejects_nan_and_inf_bytes(self):
        for bad in (math.nan, math.inf, -math.inf):
            with self.assertRaises(ValueError):
                checkpoint_limit.select_checkpoints([item("a", 1, size=bad)], 1, 10)
            with self.assertRaises(ValueError):
                checkpoint_limit.select_checkpoints([item("a", 1)], 1, bad)

    # {"責務":{"test_rejects_bool_as_number":"真偽値を数や順番として渡したとき ValueError になることを確かめる"}}
    def test_rejects_bool_as_number(self):
        with self.assertRaises(ValueError):
            checkpoint_limit.select_checkpoints([item("a", True)], 1, 10)
        with self.assertRaises(ValueError):
            checkpoint_limit.select_checkpoints([item("a", 1, size=True)], 1, 10)
        with self.assertRaises(ValueError):
            checkpoint_limit.select_checkpoints([item("a", 1)], True, 10)
        with self.assertRaises(ValueError):
            checkpoint_limit.select_checkpoints([item("a", 1)], 1, False)

    # {"責務":{"test_rejects_duplicate_names":"名前が重複するとき ValueError になることを確かめる"}}
    def test_rejects_duplicate_names(self):
        with self.assertRaises(ValueError):
            checkpoint_limit.select_checkpoints([item("a", 1), item("a", 2)], 2, 10)

    # {"責務":{"test_rejects_bad_item_fields":"空の名前・負の容量・真偽値でない最良の印を ValueError にすることを確かめる"}}
    def test_rejects_bad_item_fields(self):
        with self.assertRaises(ValueError):
            checkpoint_limit.select_checkpoints([item("", 1)], 1, 10)
        with self.assertRaises(ValueError):
            checkpoint_limit.select_checkpoints([item("a", 1, size=-1)], 1, 10)
        bad_best = {"name": "a", "order": 1, "bytes": 1, "best": 1}
        with self.assertRaises(ValueError):
            checkpoint_limit.select_checkpoints([bad_best], 1, 10)


if __name__ == "__main__":
    unittest.main()
