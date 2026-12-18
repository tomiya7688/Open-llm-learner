import unittest

from neo_min_ram_gb_text import neo_min_ram_gb_text


class NeoMinRamGbTextTest(unittest.TestCase):
    # 正常系: 計算結果と小数 1 桁の表示を確認する

    def test_computes_gb_with_one_decimal(self):
        self.assertEqual(neo_min_ram_gb_text(7000, 16), "必要 RAM 約 14.0 GB")
        self.assertEqual(neo_min_ram_gb_text(7000, 4), "必要 RAM 約 3.5 GB")

    def test_rounds_half_up_to_one_decimal(self):
        # 1 × 8 ÷ 8000 = 0.001 GB は 0.0 になる
        self.assertEqual(neo_min_ram_gb_text(1, 8), "必要 RAM 約 0.0 GB")
        # 1000 × 4 ÷ 8000 = 0.5 GB
        self.assertEqual(neo_min_ram_gb_text(1000, 4), "必要 RAM 約 0.5 GB")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range_values(self):
        with self.assertRaises(ValueError):
            neo_min_ram_gb_text(0, 8)
        with self.assertRaises(ValueError):
            neo_min_ram_gb_text(7000, 32)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_min_ram_gb_text(True, 8)
        with self.assertRaises(TypeError):
            neo_min_ram_gb_text(7000, 8.0)


if __name__ == "__main__":
    unittest.main()
