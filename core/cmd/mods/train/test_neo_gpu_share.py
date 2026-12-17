# neo_gpu_share の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"VRAM 上限 MB の切り捨て、0% と 100% の境界、不正な入力の拒否を試験する"}}
import unittest

from neo_gpu_share import vram_cap_mb


class VramCapMbTest(unittest.TestCase):
    # {"責務":{"VramCapMbTest":"vram_cap_mb の正常な計算と、拒否する入力を試験する"}}

    # 試験名: 合計に使用上限を掛けて、小数を切り捨てた MB を返す
    def test_cap_is_floored(self):
        # 8192 MB の 50% は 4096 MB
        self.assertEqual(vram_cap_mb(8192, 50), 4096)
        # 1000 MB の 33.3% は 333.0 なので 333 MB
        self.assertEqual(vram_cap_mb(1000, 33.3), 333)

    # 試験名: 上限 0% なら 0、100% なら合計をそのまま返す
    def test_zero_and_full_percent(self):
        self.assertEqual(vram_cap_mb(8192, 0), 0)
        self.assertEqual(vram_cap_mb(8192, 100), 8192)

    # 試験名: 二進誤差で 1 MB 下がらないこと（1000 MB の 29.9% は 299 MB）
    def test_decimal_value_not_lowered_by_float_error(self):
        self.assertEqual(vram_cap_mb(1000, 29.9), 299)

    # 試験名: 合計が 0 以下、または使用上限が範囲外なら ValueError にする
    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            vram_cap_mb(0, 50)
        with self.assertRaises(ValueError):
            vram_cap_mb(8192, 100.5)
        with self.assertRaises(ValueError):
            vram_cap_mb(8192, -0.5)

    # 試験名: 型が違う値（bool・小数の合計・None）は TypeError にする
    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            vram_cap_mb(True, 50)
        with self.assertRaises(TypeError):
            vram_cap_mb(1.5, 50)
        with self.assertRaises(TypeError):
            vram_cap_mb(8192, None)

    # 試験名: NaN と無限大の使用上限は ValueError にする
    def test_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            vram_cap_mb(8192, float("nan"))
        with self.assertRaises(ValueError):
            vram_cap_mb(8192, float("inf"))


if __name__ == "__main__":
    unittest.main()
