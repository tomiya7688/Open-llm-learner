import unittest

from neo_cpu_share_check_u8965 import cpu_share_check_u8965


class CpuShareCheckU8965Test(unittest.TestCase):
    # 正常系: 範囲内の値は ok、範囲外は problems に 1 件入る

    def test_ok_inside_range(self):
        self.assertEqual(cpu_share_check_u8965(0.5), {"ok": True, "problems": []})

    def test_not_ok_outside_range(self):
        self.assertEqual(
            cpu_share_check_u8965(0.05),
            {"ok": False, "problems": ["CPU 使用率の上限が範囲外"]},
        )
        self.assertEqual(
            cpu_share_check_u8965(1.5),
            {"ok": False, "problems": ["CPU 使用率の上限が範囲外"]},
        )

    # 範囲境界: 0.1 と 1.0 は含み、その外側は範囲外にする

    def test_boundary_inclusive(self):
        self.assertEqual(cpu_share_check_u8965(0.1), {"ok": True, "problems": []})
        self.assertEqual(cpu_share_check_u8965(1.0), {"ok": True, "problems": []})

    def test_boundary_just_outside(self):
        self.assertEqual(
            cpu_share_check_u8965(0.0999),
            {"ok": False, "problems": ["CPU 使用率の上限が範囲外"]},
        )
        self.assertEqual(
            cpu_share_check_u8965(1.0001),
            {"ok": False, "problems": ["CPU 使用率の上限が範囲外"]},
        )

    # 拒否系: 型違い（bool を含む）を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            cpu_share_check_u8965(True)
        with self.assertRaises(TypeError):
            cpu_share_check_u8965("0.5")
        with self.assertRaises(TypeError):
            cpu_share_check_u8965(None)


if __name__ == "__main__":
    unittest.main()
