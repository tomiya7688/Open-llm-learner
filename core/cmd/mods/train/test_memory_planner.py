# memory_planner の試験です（Issue #55）。実際の重みは扱わず、MB の数値だけで確かめます。
import unittest

import memory_planner


# 試験で使う容量の既定値を作る関数です。
def _cap(vram=100, ram=100, storage=1000, rv=0, rr=0):
    return {
        "vram_mb": vram,
        "ram_mb": ram,
        "storage_mb": storage,
        "reserve_vram_mb": rv,
        "reserve_ram_mb": rr,
    }


# 試験で使う層の列を作る関数です。
def _layers(*sizes):
    return [{"name": f"L{i}", "mb": mb} for i, mb in enumerate(sizes)]


class PlanPlacementTest(unittest.TestCase):
    # 全部が VRAM に収まる時は vram_only で、残りの量が正しいことを確かめます。
    def test_all_fit_in_vram(self):
        plan = memory_planner.plan_placement(_layers(30, 40), _cap(vram=100))
        self.assertEqual(plan["vram"], ["L0", "L1"])
        self.assertEqual(plan["ram"], [])
        self.assertEqual(plan["storage"], [])
        self.assertEqual(plan["mode"], "vram_only")
        self.assertEqual(plan["left_mb"], {"vram": 30, "ram": 100})

    # VRAM に入らなくなった後の層が RAM へ、順序どおりに入ることを確かめます。
    def test_overflow_goes_to_ram_in_order(self):
        plan = memory_planner.plan_placement(_layers(60, 50, 20), _cap(vram=100, ram=100))
        self.assertEqual(plan["vram"], ["L0"])
        self.assertEqual(plan["ram"], ["L1", "L2"])
        self.assertEqual(plan["storage"], [])
        self.assertEqual(plan["mode"], "ram_offload")
        self.assertEqual(plan["left_mb"], {"vram": 40, "ram": 30})

    # RAM にも入らない残りは保存先へ回り、方式が storage_stream になることを確かめます。
    def test_rest_goes_to_storage(self):
        plan = memory_planner.plan_placement(_layers(60, 60, 60), _cap(vram=100, ram=50, storage=200))
        self.assertEqual(plan["vram"], ["L0"])
        self.assertEqual(plan["ram"], [])
        self.assertEqual(plan["storage"], ["L1", "L2"])
        self.assertEqual(plan["mode"], "storage_stream")

    # 先頭の層が VRAM に入らない時、後ろの小さい層が VRAM に先に入らないことを確かめます。
    def test_order_is_prefix_not_knapsack(self):
        plan = memory_planner.plan_placement(_layers(80, 30, 10), _cap(vram=100, ram=0, storage=1000))
        self.assertEqual(plan["vram"], ["L0"])
        self.assertEqual(plan["storage"], ["L1", "L2"])

    # 予備（reserve）が使用可能量から引かれることを確かめます。
    def test_reserve_reduces_usable(self):
        plan = memory_planner.plan_placement(_layers(90), _cap(vram=100, rv=20, ram=0, storage=100))
        self.assertEqual(plan["vram"], [])
        self.assertEqual(plan["storage"], ["L0"])
        # 予備 20 MB を除いた 80 MB が未使用として残ることを確かめます。
        self.assertEqual(plan["left_mb"]["vram"], 80)

    # 予備が容量より大きい時は使用可能量が0になり、負の残量にならないことを確かめます。
    def test_reserve_larger_than_capacity_clamps_to_zero(self):
        plan = memory_planner.plan_placement(_layers(0), _cap(vram=10, rv=50, ram=0, storage=0))
        self.assertEqual(plan["vram"], ["L0"])
        self.assertEqual(plan["left_mb"]["vram"], 0)

    # 保存先の容量が足りない時は ValueError（日本語）になることを確かめます。
    def test_storage_shortage_raises(self):
        with self.assertRaisesRegex(ValueError, "保存先の容量が足りません"):
            memory_planner.plan_placement(_layers(60, 60, 60), _cap(vram=10, ram=10, storage=50))

    # 層の列が空の時は、何も配置せず vram_only になることを確かめます。
    def test_empty_layers_is_vram_only(self):
        plan = memory_planner.plan_placement([], _cap())
        self.assertEqual(plan["mode"], "vram_only")
        self.assertEqual(plan["vram"], [])

    # 名前の重複は配置先を決められないため ValueError になることを確かめます。
    def test_duplicate_names_raise(self):
        layers = [{"name": "A", "mb": 1}, {"name": "A", "mb": 2}]
        with self.assertRaisesRegex(ValueError, "重複"):
            memory_planner.plan_placement(layers, _cap())

    # 層の列が list でない時は ValueError になることを確かめます。
    def test_layers_not_list_raises(self):
        with self.assertRaises(ValueError):
            memory_planner.plan_placement("x", _cap())

    # 層が dict でない時は ValueError になることを確かめます。
    def test_layer_not_dict_raises(self):
        with self.assertRaises(ValueError):
            memory_planner.plan_placement([1], _cap())

    # name や mb が無い時は ValueError になることを確かめます。
    def test_layer_missing_keys_raise(self):
        with self.assertRaisesRegex(ValueError, "name と mb"):
            memory_planner.plan_placement([{"name": "A"}], _cap())

    # 名前が空文字や非文字列の時は ValueError になることを確かめます。
    def test_layer_bad_name_raises(self):
        with self.assertRaises(ValueError):
            memory_planner.plan_placement([{"name": "", "mb": 1}], _cap())
        with self.assertRaises(ValueError):
            memory_planner.plan_placement([{"name": 3, "mb": 1}], _cap())

    # mb が負や bool、小数の時は ValueError になることを確かめます。
    def test_layer_bad_mb_raises(self):
        for bad in (-1, True, 1.5, "10"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    memory_planner.plan_placement([{"name": "A", "mb": bad}], _cap())

    # 容量の辞書が無い項目を持つ時は ValueError になることを確かめます。
    def test_capacity_missing_key_raises(self):
        cap = _cap()
        del cap["storage_mb"]
        with self.assertRaisesRegex(ValueError, "storage_mb"):
            memory_planner.plan_placement(_layers(1), cap)

    # 容量が辞書でない、または負の値の時は ValueError になることを確かめます。
    def test_capacity_bad_values_raise(self):
        with self.assertRaises(ValueError):
            memory_planner.plan_placement(_layers(1), [1, 2])
        with self.assertRaises(ValueError):
            memory_planner.plan_placement(_layers(1), _cap(vram=-5))


class AutoMemoryModeTest(unittest.TestCase):
    # 全体が VRAM に収まる時は vram_only になることを確かめます。
    def test_vram_only(self):
        self.assertEqual(memory_planner.auto_memory_mode(100, _cap(vram=100)), "vram_only")

    # VRAM を超えて RAM に収まる時は ram_offload になることを確かめます。
    def test_ram_offload(self):
        self.assertEqual(memory_planner.auto_memory_mode(150, _cap(vram=100, ram=100)), "ram_offload")

    # RAM も超えて保存先に収まる時は storage_stream になることを確かめます。
    def test_storage_stream(self):
        self.assertEqual(memory_planner.auto_memory_mode(250, _cap(vram=100, ram=100, storage=100)), "storage_stream")

    # どの保存先にも収まらない時は ValueError（日本語）になることを確かめます。
    def test_too_big_raises(self):
        with self.assertRaisesRegex(ValueError, "収まりません"):
            memory_planner.auto_memory_mode(1000, _cap(vram=100, ram=100, storage=100))

    # 型が不正な total_mb は ValueError になることを確かめます。
    def test_bad_total_raises(self):
        with self.assertRaises(ValueError):
            memory_planner.auto_memory_mode(-1, _cap())
        with self.assertRaises(ValueError):
            memory_planner.auto_memory_mode("10", _cap())

    # 予備を引いた使用可能量で判定されることを確かめます。
    def test_reserve_applies(self):
        self.assertEqual(memory_planner.auto_memory_mode(90, _cap(vram=100, rv=20, ram=100)), "ram_offload")


if __name__ == "__main__":
    unittest.main()
