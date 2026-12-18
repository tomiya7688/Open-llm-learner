import unittest

from neo_cpu_share_check import neo_cpu_share_check


class NeoCpuShareCheckTest(unittest.TestCase):
    # 正常系: 範囲内の上限は ok になることを確認する

    def test_in_range_limits_are_ok(self):
        self.assertEqual(neo_cpu_share_check(1), {"ok": True, "problems": []})
        self.assertEqual(neo_cpu_share_check(50), {"ok": True, "problems": []})
        self.assertEqual(neo_cpu_share_check(100), {"ok": True, "problems": []})

    # 範囲外は problems に入ることを確認する

    def test_out_of_range_is_reported_in_problems(self):
        self.assertEqual(
            neo_cpu_share_check(0), {"ok": False, "problems": ["CPU 上限の範囲外"]}
        )
        self.assertEqual(
            neo_cpu_share_check(101), {"ok": False, "problems": ["CPU 上限の範囲外"]}
        )

    # 拒否系: 型違いを確認する

    def test_bool_and_wrong_types_are_type_error(self):
        with self.assertRaises(TypeError):
            neo_cpu_share_check(True)
        with self.assertRaises(TypeError):
            neo_cpu_share_check(50.0)
        with self.assertRaises(TypeError):
            neo_cpu_share_check("50")


if __name__ == "__main__":
    unittest.main()
