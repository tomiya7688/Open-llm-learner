import unittest

from neo_offload_need_check import neo_offload_need_check


class NeoOffloadNeedCheckTest(unittest.TestCase):
    # 正常系: 足りていれば ok、足りず none なら問題、オフロードがあれば足りなくても ok

    def test_enough_vram_is_ok(self):
        self.assertEqual(neo_offload_need_check(6.0, 8.0, "none"), {"ok": True, "problems": []})

    def test_short_vram_without_offload_is_reported(self):
        result = neo_offload_need_check(10.0, 8.0, "none")
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["VRAM が足りない"])

    def test_short_vram_with_offload_is_ok(self):
        self.assertTrue(neo_offload_need_check(10.0, 8.0, "cpu")["ok"])
        self.assertTrue(neo_offload_need_check(10.0, 8.0, "disk")["ok"])

    # 境界: 必要量と空き量が等しい場合、必要量 0、空き 0

    def test_equal_need_and_free_is_ok(self):
        self.assertTrue(neo_offload_need_check(8.0, 8.0, "none")["ok"])

    def test_zero_need_is_ok(self):
        self.assertTrue(neo_offload_need_check(0, 0, "none")["ok"])

    def test_zero_free_with_need_is_reported(self):
        self.assertFalse(neo_offload_need_check(0.5, 0, "none")["ok"])

    # 拒否系: 型違い・負の値・未知の方式

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_offload_need_check(True, 8.0, "none")

    def test_non_str_offload_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_offload_need_check(1.0, 8.0, None)

    def test_negative_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_offload_need_check(-1.0, 8.0, "none")

    def test_nan_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_offload_need_check(1.0, float("nan"), "none")

    def test_unknown_offload_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_offload_need_check(1.0, 8.0, "gpu")


if __name__ == "__main__":
    unittest.main()
