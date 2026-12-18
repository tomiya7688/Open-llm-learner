import unittest

from neo_ram_free_check_u8963 import ram_free_check_u8963


class RamFreeCheckU8963Test(unittest.TestCase):
    # 正常系: 空きメモリが足りる場合と足りない場合を確認する

    def test_ok_when_free_is_enough(self):
        self.assertEqual(ram_free_check_u8963(16.0, 8.0), {"ok": True, "problems": []})

    def test_not_ok_when_free_is_short(self):
        self.assertEqual(
            ram_free_check_u8963(7.5, 8.0),
            {"ok": False, "problems": ["メモリが不足"]},
        )

    # 範囲境界: 空きと必要量が等しい場合と 0 の場合を確認する

    def test_boundary_equal_is_ok(self):
        self.assertEqual(ram_free_check_u8963(8.0, 8.0), {"ok": True, "problems": []})

    def test_boundary_zero(self):
        self.assertEqual(ram_free_check_u8963(0.0, 0.0), {"ok": True, "problems": []})
        self.assertEqual(
            ram_free_check_u8963(0.0, 0.1),
            {"ok": False, "problems": ["メモリが不足"]},
        )

    # 拒否系: 型違い（bool を含む）、負、有限でない値を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            ram_free_check_u8963(True, 1.0)
        with self.assertRaises(TypeError):
            ram_free_check_u8963(1.0, False)
        with self.assertRaises(TypeError):
            ram_free_check_u8963("8.0", 1.0)

    def test_rejects_negative_or_nonfinite(self):
        with self.assertRaises(ValueError):
            ram_free_check_u8963(-1.0, 0.0)
        with self.assertRaises(ValueError):
            ram_free_check_u8963(1.0, -0.5)
        with self.assertRaises(ValueError):
            ram_free_check_u8963(float("nan"), 1.0)
        with self.assertRaises(ValueError):
            ram_free_check_u8963(1.0, float("inf"))


if __name__ == "__main__":
    unittest.main()
