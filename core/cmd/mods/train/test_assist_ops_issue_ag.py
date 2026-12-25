# assist_ops_issue_ag（メモリ配置の計画の op 入口）の試験です（Issue #55）。
import unittest

import assist_ops_issue_ag


# 試験で使う要求の辞書を作る関数です。
def _params():
    return {
        "layers": [{"name": "A", "mb": 60}, {"name": "B", "mb": 60}],
        "capacity": {
            "vram_mb": 100,
            "ram_mb": 100,
            "storage_mb": 0,
            "reserve_vram_mb": 0,
            "reserve_ram_mb": 0,
        },
    }


class RunMemoryPlanTest(unittest.TestCase):
    # 要求から計画と方式が返ることを確かめます。
    def test_returns_plan_and_mode(self):
        result = assist_ops_issue_ag.run_memory_plan(_params())
        self.assertEqual(result["mode"], "ram_offload")
        self.assertEqual(result["plan"]["vram"], ["A"])
        self.assertEqual(result["plan"]["ram"], ["B"])

    # 辞書でない要求は TypeError になることを確かめます。
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_ag.run_memory_plan([1, 2])

    # layers が無い時は ValueError（日本語）になることを確かめます。
    def test_missing_layers_raises(self):
        params = _params()
        del params["layers"]
        with self.assertRaisesRegex(ValueError, "layers"):
            assist_ops_issue_ag.run_memory_plan(params)

    # capacity が無い時は ValueError（日本語）になることを確かめます。
    def test_missing_capacity_raises(self):
        params = _params()
        del params["capacity"]
        with self.assertRaisesRegex(ValueError, "capacity"):
            assist_ops_issue_ag.run_memory_plan(params)

    # 両方が無い時は、不足の項目名を両方とも含むことを確かめます。
    def test_missing_both_lists_both(self):
        with self.assertRaisesRegex(ValueError, "layers, capacity"):
            assist_ops_issue_ag.run_memory_plan({})

    # 層や容量の不正は memory_planner の ValueError がそのまま出ることを確かめます。
    def test_invalid_layers_propagates_value_error(self):
        params = _params()
        params["layers"] = [{"name": "A", "mb": -1}]
        with self.assertRaises(ValueError):
            assist_ops_issue_ag.run_memory_plan(params)

    # 保存先が足りない時も ValueError になることを確かめます。
    def test_storage_shortage_propagates(self):
        params = _params()
        params["layers"] = [{"name": "A", "mb": 500}]
        with self.assertRaisesRegex(ValueError, "保存先"):
            assist_ops_issue_ag.run_memory_plan(params)


class OpsTableTest(unittest.TestCase):
    # op 名が utility_memory_plan で、対応する関数を指すことを確かめます。
    def test_ops_maps_name_to_function(self):
        self.assertIs(assist_ops_issue_ag.OPS["utility_memory_plan"], assist_ops_issue_ag.run_memory_plan)

    # OPS にはこの op だけが入っていることを確かめます。
    def test_ops_has_only_one_entry(self):
        self.assertEqual(list(assist_ops_issue_ag.OPS.keys()), ["utility_memory_plan"])


if __name__ == "__main__":
    unittest.main()
