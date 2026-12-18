import unittest

from neo_ram_free_text import neo_ram_free_text


class NeoRamFreeTextTest(unittest.TestCase):
    # 正常系: 小数 1 桁の表示と四捨五入を確認する

    def test_shows_one_decimal(self):
        self.assertEqual(neo_ram_free_text(16.0), "空き RAM 16.0 GB")
        self.assertEqual(neo_ram_free_text(0), "空き RAM 0.0 GB")

    def test_rounds_half_up_to_one_decimal(self):
        self.assertEqual(neo_ram_free_text(3.25), "空き RAM 3.3 GB")
        self.assertEqual(neo_ram_free_text(3.2), "空き RAM 3.2 GB")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_or_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_ram_free_text(-1.0)
        with self.assertRaises(ValueError):
            neo_ram_free_text(float("inf"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_ram_free_text(False)
        with self.assertRaises(TypeError):
            neo_ram_free_text(None)


if __name__ == "__main__":
    unittest.main()
