"""neo_registry_check の試験。外部接続・ファイル書き込みは行わない。"""

import unittest

from neo_registry_check import check_registry


class CheckRegistryNormalTest(unittest.TestCase):
    """正常系の試験。"""

    def test_valid_registry_is_ok(self):
        # 全要素が name と adopted を正しく持てば ok になる
        registry = [
            {"name": "lora", "adopted": True},
            {"name": "qlora", "adopted": False},
        ]
        self.assertEqual(check_registry(registry), {"ok": True, "problems": []})

    def test_empty_registry_is_ok(self):
        # 空の登録は問題なし
        self.assertEqual(check_registry([]), {"ok": True, "problems": []})


class CheckRegistryRejectTest(unittest.TestCase):
    """拒否系の試験。問題は例外ではなく problems に記録されることも確かめる。"""

    def test_missing_adopted_is_recorded_as_problem(self):
        # adopted が無ければ problems に記録される（例外にはならない）
        result = check_registry([{"name": "lora"}])
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("adopted がありません", result["problems"][0])

    def test_empty_name_and_non_bool_adopted_are_recorded(self):
        # 空の name と bool でない adopted は、それぞれ問題として記録される
        result = check_registry([{"name": "  ", "adopted": "yes"}])
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)

    def test_non_dict_element_is_recorded_as_problem(self):
        # dict でない要素は例外にせず problems に記録する
        result = check_registry(["lora"])
        self.assertFalse(result["ok"])
        self.assertIn("dict ではありません", result["problems"][0])

    def test_non_list_registry_raises_type_error(self):
        # registry が list でなければ TypeError
        with self.assertRaises(TypeError):
            check_registry(("lora", True))

    def test_dict_registry_raises_type_error(self):
        # registry が dict なら TypeError
        with self.assertRaises(TypeError):
            check_registry({"name": "lora", "adopted": True})


if __name__ == "__main__":
    unittest.main()
