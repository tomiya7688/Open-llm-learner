import unittest

from neo_vram_reserve_check_u9097 import neo_vram_reserve_check_u9097


class NeoVramReserveCheckU9097Test(unittest.TestCase):
    # 正常系: 残す量が全体以下なら ok、超えたら問題を返す

    def test_reserve_within_total_is_ok(self):
        self.assertEqual(neo_vram_reserve_check_u9097(2.0, 8.0), {"ok": True, "problems": []})

    def test_reserve_over_total_is_reported(self):
        result = neo_vram_reserve_check_u9097(9.0, 8.0)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["残す VRAM が多すぎる"])

    # 境界: 残す量 0 と、残す量と全体が等しい場合

    def test_zero_reserve_is_ok(self):
        self.assertTrue(neo_vram_reserve_check_u9097(0, 8)["ok"])

    def test_reserve_equal_to_total_is_ok(self):
        self.assertTrue(neo_vram_reserve_check_u9097(8.0, 8.0)["ok"])

    def test_total_must_be_positive(self):
        with self.assertRaises(ValueError):
            neo_vram_reserve_check_u9097(0.0, 0.0)

    def test_negative_reserve_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_vram_reserve_check_u9097(-1.0, 8.0)

    def test_nan_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_vram_reserve_check_u9097(float("nan"), 8.0)

    # 拒否系: 型違い（bool を含む）

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_vram_reserve_check_u9097(True, 8.0)
        with self.assertRaises(TypeError):
            neo_vram_reserve_check_u9097(1.0, False)

    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_vram_reserve_check_u9097("2", 8.0)


if __name__ == "__main__":
    unittest.main()
