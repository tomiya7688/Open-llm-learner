import unittest

from neo_param_count_text import param_count_text


class ParamCountTextTest(unittest.TestCase):
    # 正常系: 億・万・個の各単位の表記を確認する

    def test_shows_oku_with_one_decimal(self):
        self.assertEqual(param_count_text(120_000_000), "1.2 億")
        self.assertEqual(param_count_text(1_000_000_000), "10 億")

    def test_shows_man_and_plain_count(self):
        self.assertEqual(param_count_text(8_500_000), "850 万")
        self.assertEqual(param_count_text(3400), "3,400 個")

    # 境界値: 単位の切り替えと小数の扱いを確認する

    def test_boundaries_switch_units(self):
        self.assertEqual(param_count_text(1), "1 個")
        self.assertEqual(param_count_text(9999), "9,999 個")
        self.assertEqual(param_count_text(10_000), "1 万")
        self.assertEqual(param_count_text(100_000_000), "1 億")

    def test_rounds_and_drops_trailing_zero(self):
        self.assertEqual(param_count_text(12_345_678), "1,234.6 万")
        self.assertEqual(param_count_text(15_000), "1.5 万")
        self.assertEqual(param_count_text(10_050_000), "1,005 万")

    # 拒否系: 型違いと範囲外を確認する

    def test_rejects_bool_float_and_str(self):
        with self.assertRaises(TypeError):
            param_count_text(True)
        with self.assertRaises(TypeError):
            param_count_text(1.0)
        with self.assertRaises(TypeError):
            param_count_text("3")

    def test_rejects_less_than_one(self):
        with self.assertRaises(ValueError):
            param_count_text(0)
        with self.assertRaises(ValueError):
            param_count_text(-5)


if __name__ == "__main__":
    unittest.main()
