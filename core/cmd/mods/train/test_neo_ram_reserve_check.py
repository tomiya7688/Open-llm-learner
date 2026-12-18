import unittest

from neo_ram_reserve_check import neo_ram_reserve_check


class NeoRamReserveCheckTest(unittest.TestCase):
    # 正常系: 残す量が全体以下なら ok、超えたら問題を返す

    def test_reserve_within_total_is_ok(self):
        self.assertEqual(neo_ram_reserve_check(4.0, 32.0), {"ok": True, "problems": []})

    def test_reserve_over_total_is_reported(self):
        result = neo_ram_reserve_check(33.5, 32.0)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["残す RAM が多すぎる"])

    # 境界: 残す量 0、残す量と全体が等しい場合、全体が 0 以下の場合

    def test_zero_reserve_is_ok(self):
        self.assertTrue(neo_ram_reserve_check(0, 32)["ok"])

    def test_reserve_equal_to_total_is_ok(self):
        self.assertTrue(neo_ram_reserve_check(32, 32)["ok"])

    def test_total_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_ram_reserve_check(0.0, 0.0)

    def test_negative_reserve_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_ram_reserve_check(-0.5, 32.0)

    def test_infinite_total_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_ram_reserve_check(1.0, float("inf"))

    # 拒否系: 型違い（bool を含む）

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_ram_reserve_check(True, 32.0)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_ram_reserve_check(1.0, None)


if __name__ == "__main__":
    unittest.main()
