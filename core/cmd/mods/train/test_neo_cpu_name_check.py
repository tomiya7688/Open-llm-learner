import unittest

from neo_cpu_name_check import cpu_name_check


class CpuNameCheckTest(unittest.TestCase):
    # 正常系: 問題が無い入力を確認する

    def test_normal_input_is_ok(self):
        self.assertEqual(
            cpu_name_check(8, "Ryzen 7"), {"ok": True, "problems": []}
        )

    # 境界値: コア数と名前の長さの上限を確認する

    def test_core_count_boundaries_are_ok(self):
        self.assertTrue(cpu_name_check(1, "CPU")["ok"])
        self.assertTrue(cpu_name_check(512, "CPU")["ok"])

    def test_name_length_boundary(self):
        self.assertTrue(cpu_name_check(4, "x" * 120)["ok"])
        result = cpu_name_check(4, "x" * 121)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 問題系: 名前の空を確認する

    def test_empty_name_is_listed_as_problem(self):
        self.assertEqual(cpu_name_check(4, "")["problems"], ["名前が空です"])
        self.assertEqual(cpu_name_check(4, "  ")["problems"], ["名前が空です"])

    # 拒否系: 範囲外と型違いを確認する

    def test_core_count_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            cpu_name_check(0, "CPU")
        with self.assertRaises(ValueError):
            cpu_name_check(513, "CPU")

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            cpu_name_check(True, "CPU")
        with self.assertRaises(TypeError):
            cpu_name_check(8.0, "CPU")
        with self.assertRaises(TypeError):
            cpu_name_check(8, None)


if __name__ == "__main__":
    unittest.main()
