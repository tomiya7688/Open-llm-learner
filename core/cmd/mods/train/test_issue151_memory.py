# Issue #151 の階層メモリ（issue151_memory.py）の試験
# 溢れの昇格・最後のレベルでの LRU 退避・更新時のレベル維持・命中率の丸めを確かめる
import copy
import unittest

import issue151_memory as mem_mod


class NewMemoryTest(unittest.TestCase):
    # 容量リストの作成と検証を確かめる

    def test_new_memory_builds_empty_levels(self):
        # 正しい容量なら空の項目を持つ dict を返す
        self.assertEqual(mem_mod.new_memory([2, 3]), {"levels": [2, 3], "items": []})

    def test_new_memory_rejects_non_list(self):
        # list 以外は TypeError にする
        with self.assertRaises(TypeError):
            mem_mod.new_memory((1, 2))

    def test_new_memory_rejects_empty_levels(self):
        # 階層が 0 個のメモリは作れない
        with self.assertRaises(ValueError):
            mem_mod.new_memory([])

    def test_new_memory_rejects_zero_capacity(self):
        # 容量 0 は認めない
        with self.assertRaises(ValueError):
            mem_mod.new_memory([1, 0])

    def test_new_memory_rejects_bool_capacity(self):
        # bool は int の部分型だが容量として拒否する
        with self.assertRaises(ValueError):
            mem_mod.new_memory([True])

    def test_new_memory_rejects_float_capacity(self):
        # 小数の容量は拒否する
        with self.assertRaises(ValueError):
            mem_mod.new_memory([1.5])


class StoreTest(unittest.TestCase):
    # 格納・昇格・退避・更新の振る舞いを確かめる

    def test_first_key_goes_to_level_zero(self):
        # 初めての鍵は最上位（level 0）に入る
        mem = mem_mod.store(mem_mod.new_memory([2]), "a", 1)
        self.assertEqual(mem["items"], [{"key": "a", "level": 0, "tick": 1}])

    def test_overflow_promotes_oldest_to_next_level(self):
        # 容量 1 の最上位に 2 つ入ると、古い方が次のレベルへ送られる
        mem = mem_mod.new_memory([1, 2])
        mem = mem_mod.store(mem, "a", 1)
        mem = mem_mod.store(mem, "b", 2)
        self.assertEqual(mem_mod.lookup(mem, "a"), 1)
        self.assertEqual(mem_mod.lookup(mem, "b"), 0)

    def test_last_level_evicts_least_recently_used(self):
        # 最後のレベルからは最も古い項目が捨てられる
        mem = mem_mod.new_memory([1, 1])
        for tick, key in enumerate(["a", "b", "c"], start=1):
            mem = mem_mod.store(mem, key, tick)
        self.assertIsNone(mem_mod.lookup(mem, "a"))
        self.assertEqual(mem_mod.lookup(mem, "b"), 1)
        self.assertEqual(mem_mod.lookup(mem, "c"), 0)

    def test_cascade_through_three_levels(self):
        # 溢れは階層を順に下り、最後で捨てられる
        mem = mem_mod.new_memory([1, 1, 1])
        for tick, key in enumerate(["a", "b", "c", "d"], start=1):
            mem = mem_mod.store(mem, key, tick)
        self.assertIsNone(mem_mod.lookup(mem, "a"))
        self.assertEqual(mem_mod.lookup(mem, "b"), 2)
        self.assertEqual(mem_mod.lookup(mem, "c"), 1)
        self.assertEqual(mem_mod.lookup(mem, "d"), 0)

    def test_refresh_keeps_level(self):
        # 既存の鍵を再格納すると、レベルは保ったまま tick だけ更新される
        mem = mem_mod.new_memory([1, 2])
        mem = mem_mod.store(mem, "a", 1)
        mem = mem_mod.store(mem, "b", 2)
        self.assertEqual(mem_mod.lookup(mem, "a"), 1)
        mem = mem_mod.store(mem, "a", 3)
        self.assertEqual(mem_mod.lookup(mem, "a"), 1)
        a_item = [item for item in mem["items"] if item["key"] == "a"][0]
        self.assertEqual(a_item["tick"], 3)

    def test_refresh_protects_from_eviction(self):
        # 再格納で新しくなった鍵は、古い鍵より後まで残る
        mem = mem_mod.new_memory([2])
        mem = mem_mod.store(mem, "a", 1)
        mem = mem_mod.store(mem, "b", 2)
        mem = mem_mod.store(mem, "a", 3)
        mem = mem_mod.store(mem, "c", 4)
        self.assertIsNone(mem_mod.lookup(mem, "b"))
        self.assertEqual(mem_mod.lookup(mem, "a"), 0)
        self.assertEqual(mem_mod.lookup(mem, "c"), 0)

    def test_ties_on_tick_break_by_key(self):
        # tick が同じなら key の辞書順が小さい方を古いとみなす
        mem = mem_mod.new_memory([1, 1])
        mem = mem_mod.store(mem, "a", 5)
        mem = mem_mod.store(mem, "b", 5)
        self.assertEqual(mem_mod.lookup(mem, "a"), 1)
        mem = mem_mod.store(mem, "c", 5)
        self.assertIsNone(mem_mod.lookup(mem, "a"))
        self.assertEqual(mem_mod.lookup(mem, "b"), 1)
        self.assertEqual(mem_mod.lookup(mem, "c"), 0)

    def test_store_does_not_mutate_input(self):
        # 入力のメモリは変更されず、新しい dict が返る
        mem = mem_mod.store(mem_mod.new_memory([1, 1]), "a", 1)
        snapshot = copy.deepcopy(mem)
        result = mem_mod.store(mem, "b", 2)
        self.assertEqual(mem, snapshot)
        self.assertIsNot(result, mem)

    def test_store_rejects_non_string_key(self):
        # 鍵が文字列でなければ TypeError にする
        with self.assertRaises(TypeError):
            mem_mod.store(mem_mod.new_memory([1]), 3, 1)

    def test_store_rejects_bool_tick(self):
        # tick に bool を使えば TypeError にする
        with self.assertRaises(TypeError):
            mem_mod.store(mem_mod.new_memory([1]), "a", True)

    def test_store_rejects_broken_memory(self):
        # levels が無いメモリは ValueError にする
        with self.assertRaises(ValueError):
            mem_mod.store({"items": []}, "a", 1)


class LookupTest(unittest.TestCase):
    # 参照の結果（レベル・None）を確かめる

    def test_lookup_returns_none_for_absent_key(self):
        # 格納されていない鍵は None を返す
        self.assertIsNone(mem_mod.lookup(mem_mod.new_memory([1]), "zzz"))

    def test_lookup_returns_level_of_present_key(self):
        # 格納済みの鍵はそのレベルを返す
        mem = mem_mod.store(mem_mod.new_memory([1]), "a", 1)
        self.assertEqual(mem_mod.lookup(mem, "a"), 0)

    def test_lookup_rejects_non_string_key(self):
        # 参照する鍵が文字列でなければ TypeError にする
        with self.assertRaises(TypeError):
            mem_mod.lookup(mem_mod.new_memory([1]), None)


class HitRateTest(unittest.TestCase):
    # 命中率の丸めと入力検証を確かめる

    def test_hit_rate_rounds_to_four_decimals(self):
        # 1/3 は 0.3333、2/3 は 0.6667 に丸める
        self.assertEqual(mem_mod.hit_rate(1, 3), 0.3333)
        self.assertEqual(mem_mod.hit_rate(2, 3), 0.6667)

    def test_hit_rate_bounds(self):
        # 0 件命中と全件命中の両端を確かめる
        self.assertEqual(mem_mod.hit_rate(0, 5), 0.0)
        self.assertEqual(mem_mod.hit_rate(5, 5), 1.0)

    def test_hit_rate_rejects_zero_lookups(self):
        # 参照数 0 は割れないので ValueError にする
        with self.assertRaises(ValueError):
            mem_mod.hit_rate(0, 0)

    def test_hit_rate_rejects_hits_above_lookups(self):
        # 命中数が参照数を超えれば ValueError にする
        with self.assertRaises(ValueError):
            mem_mod.hit_rate(4, 3)

    def test_hit_rate_rejects_negative_hits(self):
        # 負の命中数は ValueError にする
        with self.assertRaises(ValueError):
            mem_mod.hit_rate(-1, 3)

    def test_hit_rate_rejects_bool(self):
        # bool は整数として扱わず TypeError にする
        with self.assertRaises(TypeError):
            mem_mod.hit_rate(True, 3)


if __name__ == "__main__":
    unittest.main()
