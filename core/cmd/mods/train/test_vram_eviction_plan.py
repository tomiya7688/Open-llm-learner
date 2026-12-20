"""vram_eviction_plan.plan_eviction の単体試験。"""

import math
import unittest

from vram_eviction_plan import plan_eviction


def _b(name, mb, idle):
    # 試験用のブロックを作る小さな補助関数。
    return {"name": name, "mb": mb, "idle_seconds": idle}


class PlanEvictionTest(unittest.TestCase):
    # 必要量を満たせる時、待機時間の長いものから必要な分だけ選ばれることを確かめる。
    def test_enough_selects_longest_idle_first(self):
        blocks = [_b("a", 100, 5.0), _b("b", 200, 50.0), _b("c", 300, 1.0)]
        result = plan_eviction(blocks, 150)
        self.assertEqual(result, {"evict": ["b"], "freed_mb": 200, "enough": True})

    # 1 件では足りず、複数件を追加して必要量を満たすことを確かめる。
    def test_enough_with_multiple_blocks(self):
        blocks = [_b("a", 100, 5.0), _b("b", 200, 50.0), _b("c", 300, 1.0)]
        result = plan_eviction(blocks, 250)
        self.assertEqual(result, {"evict": ["b", "a"], "freed_mb": 300, "enough": True})

    # 全部を退避しても足りない時は、全候補を返し enough を False にすることを確かめる。
    def test_not_enough_evicts_all_and_reports_false(self):
        blocks = [_b("a", 100, 5.0), _b("b", 200, 50.0)]
        result = plan_eviction(blocks, 1000)
        self.assertEqual(result, {"evict": ["b", "a"], "freed_mb": 300, "enough": False})

    # idle_seconds が同値の時は name の順に並ぶことを確かめる。
    def test_equal_idle_uses_name_order(self):
        blocks = [_b("zeta", 100, 10.0), _b("alpha", 100, 10.0), _b("mid", 100, 10.0)]
        result = plan_eviction(blocks, 150)
        self.assertEqual(result["evict"], ["alpha", "mid"])
        self.assertEqual(result["freed_mb"], 200)
        self.assertTrue(result["enough"])

    # 空の blocks では、退避なし・解放 0・enough False を返すことを確かめる。
    def test_empty_blocks(self):
        result = plan_eviction([], 10)
        self.assertEqual(result, {"evict": [], "freed_mb": 0, "enough": False})

    # 入力の blocks が変更されないことを確かめる。
    def test_input_not_mutated(self):
        blocks = [_b("b", 200, 50.0), _b("a", 100, 5.0)]
        snapshot = [dict(x) for x in blocks]
        plan_eviction(blocks, 50)
        self.assertEqual(blocks, snapshot)

    # need_mb の不正値（int でない・bool・0 以下）を ValueError にすることを確かめる。
    def test_invalid_need_mb(self):
        blocks = [_b("a", 100, 1.0)]
        for bad in (0, -1, 1.5, "10", None, True, False):
            with self.subTest(need_mb=bad):
                with self.assertRaises(ValueError):
                    plan_eviction(blocks, bad)

    # blocks が list でない時に ValueError にすることを確かめる。
    def test_blocks_not_list(self):
        for bad in (None, {"name": "a"}, ("a",), "abc"):
            with self.subTest(blocks=bad):
                with self.assertRaises(ValueError):
                    plan_eviction(bad, 10)

    # 要素の型・値の不正（dict でない・キー欠落・name/mb/idle_seconds の不正）を ValueError にすることを確かめる。
    def test_invalid_block_elements(self):
        bad_blocks = [
            ["a", 100, 1.0],
            {"name": "a", "mb": 100},
            {"mb": 100, "idle_seconds": 1.0},
            {"name": 1, "mb": 100, "idle_seconds": 1.0},
            {"name": "a", "mb": -1, "idle_seconds": 1.0},
            {"name": "a", "mb": 1.5, "idle_seconds": 1.0},
            {"name": "a", "mb": True, "idle_seconds": 1.0},
            {"name": "a", "mb": 100, "idle_seconds": -0.1},
            {"name": "a", "mb": 100, "idle_seconds": math.nan},
            {"name": "a", "mb": 100, "idle_seconds": math.inf},
            {"name": "a", "mb": 100, "idle_seconds": "1"},
            {"name": "a", "mb": 100, "idle_seconds": False},
        ]
        for bad in bad_blocks:
            with self.subTest(block=bad):
                with self.assertRaises(ValueError):
                    plan_eviction([_b("ok", 10, 1.0), bad], 5)


if __name__ == "__main__":
    unittest.main()
