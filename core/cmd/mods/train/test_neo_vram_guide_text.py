import unittest

from neo_vram_guide_text import vram_guide_text


class VramGuideTextTest(unittest.TestCase):
    # 正常系: 各段階の代表値を確認する

    def test_zero_means_no_gpu(self):
        self.assertEqual(vram_guide_text(0), "GPU なし")

    def test_low_typical_value(self):
        self.assertEqual(vram_guide_text(4), "低（6 GB 未満）")

    def test_mid_typical_value_with_float(self):
        self.assertEqual(vram_guide_text(8.5), "中（6〜12 GB）")

    def test_high_typical_value(self):
        self.assertEqual(vram_guide_text(16), "高（12〜24 GB）")

    def test_top_typical_value(self):
        self.assertEqual(vram_guide_text(80), "最上位（24 GB 以上）")

    # 境界値: 6・12・24 GB ちょうどは上の段階に入る

    def test_boundary_6_is_mid(self):
        self.assertEqual(vram_guide_text(6), "中（6〜12 GB）")
        self.assertEqual(vram_guide_text(5.999), "低（6 GB 未満）")

    def test_boundary_12_is_high(self):
        self.assertEqual(vram_guide_text(12), "高（12〜24 GB）")
        self.assertEqual(vram_guide_text(11.999), "中（6〜12 GB）")

    def test_boundary_24_is_top(self):
        self.assertEqual(vram_guide_text(24), "最上位（24 GB 以上）")
        self.assertEqual(vram_guide_text(23.999), "高（12〜24 GB）")

    # 値エラー系: 負の値、nan、inf は ValueError

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            vram_guide_text(-1)

    def test_nan_and_inf_raise_value_error(self):
        for value in (float("nan"), float("inf")):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    vram_guide_text(value)

    # 型エラー系: 数値以外（bool を含む）は TypeError

    def test_bool_and_str_raise_type_error(self):
        for value in (True, "8"):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    vram_guide_text(value)


if __name__ == "__main__":
    unittest.main()
