import unittest

from neo_disk_free_check import disk_free_check


class DiskFreeCheckTest(unittest.TestCase):
    # 正常系: 空きが足りる場合と足りない場合を確認する

    def test_ok_when_free_is_enough(self):
        self.assertEqual(disk_free_check(100, 50), {"ok": True, "problems": []})

    def test_not_ok_when_free_is_short(self):
        self.assertEqual(
            disk_free_check(49, 50),
            {"ok": False, "problems": ["空き容量が不足"]},
        )

    # 範囲境界: 空きと必要量が等しい場合と 0 の場合を確認する

    def test_boundary_equal_is_ok(self):
        self.assertEqual(disk_free_check(50, 50), {"ok": True, "problems": []})

    def test_boundary_zero(self):
        self.assertEqual(disk_free_check(0, 0), {"ok": True, "problems": []})
        self.assertEqual(
            disk_free_check(0, 1),
            {"ok": False, "problems": ["空き容量が不足"]},
        )

    # 拒否系: 型違い（bool を含む）と負の値を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            disk_free_check(True, 1)
        with self.assertRaises(TypeError):
            disk_free_check(1, False)
        with self.assertRaises(TypeError):
            disk_free_check(10.0, 1)
        with self.assertRaises(TypeError):
            disk_free_check(10, "1")

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            disk_free_check(-1, 0)
        with self.assertRaises(ValueError):
            disk_free_check(0, -1)


if __name__ == "__main__":
    unittest.main()
