import unittest

from neo_vram_free_text import neo_vram_free_text


class NeoVramFreeTextTest(unittest.TestCase):
    # 正常系: 小数 1 桁の表示と四捨五入を確認する

    def test_shows_one_decimal(self):
        self.assertEqual(neo_vram_free_text(8.0), "空き VRAM 8.0 GB")
        self.assertEqual(neo_vram_free_text(0), "空き VRAM 0.0 GB")

    def test_rounds_half_up_to_one_decimal(self):
        self.assertEqual(neo_vram_free_text(7.25), "空き VRAM 7.3 GB")
        self.assertEqual(neo_vram_free_text(7.2), "空き VRAM 7.2 GB")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_or_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_vram_free_text(-0.1)
        with self.assertRaises(ValueError):
            neo_vram_free_text(float("nan"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_vram_free_text(True)
        with self.assertRaises(TypeError):
            neo_vram_free_text("8.0")


if __name__ == "__main__":
    unittest.main()
