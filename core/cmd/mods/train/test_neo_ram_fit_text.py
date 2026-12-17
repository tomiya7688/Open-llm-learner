import unittest

from neo_ram_fit_text import ram_fit_text


class RamFitTextTest(unittest.TestCase):
    # 正常系: 余りと不足の表示を確認する

    def test_shows_surplus_when_enough(self):
        self.assertEqual(ram_fit_text(8, 10), "RAM が足りる（余り 2.0 GB）")

    def test_shows_shortage_when_not_enough(self):
        self.assertEqual(ram_fit_text(10, 8.5), "RAM が不足（不足 1.5 GB）")

    # 境界値: 同量と小数1桁の丸めを確認する

    def test_equal_amounts_count_as_enough(self):
        self.assertEqual(ram_fit_text(4, 4), "RAM が足りる（余り 0.0 GB）")

    def test_rounds_difference_to_one_decimal(self):
        self.assertEqual(ram_fit_text(1.0, 1.26), "RAM が足りる（余り 0.3 GB）")

    def test_rounds_shortage_to_one_decimal(self):
        self.assertEqual(ram_fit_text(16.0, 10.44), "RAM が不足（不足 5.6 GB）")
        self.assertEqual(ram_fit_text(2, 1.0), "RAM が不足（不足 1.0 GB）")

    # 拒否系: 型違いと範囲外を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            ram_fit_text(True, 1)
        with self.assertRaises(TypeError):
            ram_fit_text(1, "2")

    def test_rejects_negative_or_nonfinite(self):
        with self.assertRaises(ValueError):
            ram_fit_text(-1, 2)
        with self.assertRaises(ValueError):
            ram_fit_text(1, float("inf"))


if __name__ == "__main__":
    unittest.main()
