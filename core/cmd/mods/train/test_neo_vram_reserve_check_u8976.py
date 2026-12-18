# 判断: 純粋関数。副作用なし。
import unittest

from neo_vram_reserve_check_u8976 import neo_vram_reserve_check_u8976


class TestNeoVramReserveCheckU8976(unittest.TestCase):
    # 正常系: 留保が空き以下なら ok、超えたら problems に入る

    def test_reserve_fits(self):
        self.assertEqual(neo_vram_reserve_check_u8976(4.0, 8.0), {"ok": True, "problems": []})

    def test_reserve_exceeds_free(self):
        result = neo_vram_reserve_check_u8976(9.0, 8.0)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["留保が空きを超える"])

    # 範囲境界: 同じ値は ok、0 は有効、負と非有限は ValueError

    def test_boundary_equal_is_ok(self):
        self.assertTrue(neo_vram_reserve_check_u8976(8.0, 8.0)["ok"])

    def test_boundary_zero_is_ok(self):
        self.assertTrue(neo_vram_reserve_check_u8976(0, 0.0)["ok"])

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_vram_reserve_check_u8976(-1.0, 8.0)
        with self.assertRaises(ValueError):
            neo_vram_reserve_check_u8976(1.0, -0.5)

    def test_non_finite_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_vram_reserve_check_u8976(float("nan"), 8.0)
        with self.assertRaises(ValueError):
            neo_vram_reserve_check_u8976(1.0, float("inf"))

    # 型エラー: 数値でないもの・bool は TypeError

    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_vram_reserve_check_u8976("4", 8.0)
        with self.assertRaises(TypeError):
            neo_vram_reserve_check_u8976(4.0, None)

    def test_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_vram_reserve_check_u8976(True, 8.0)
        with self.assertRaises(TypeError):
            neo_vram_reserve_check_u8976(1.0, False)


if __name__ == "__main__":
    unittest.main()
