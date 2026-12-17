"""neo_lr_text の試験。正常系と拒否系を確かめる。"""

import unittest

from neo_lr_text import lr_line


class TestLrLine(unittest.TestCase):
    # 正常系: 0.0003 は有効数字 4 桁の表示になること
    def test_formats_small_value(self):
        self.assertEqual(lr_line(0.0003), "学習率 0.0003")

    # 正常系: 整数の 1 も表示できること
    def test_formats_int(self):
        self.assertEqual(lr_line(1), "学習率 1")

    # 正常系: 有効数字 4 桁に丸められること
    def test_rounds_to_four_significant_digits(self):
        self.assertEqual(lr_line(0.00012345), "学習率 0.0001234")

    # 拒否系: 0 以下と nan・inf は ValueError
    def test_non_positive_or_non_finite_raises_value_error(self):
        with self.assertRaises(ValueError):
            lr_line(0.0)
        with self.assertRaises(ValueError):
            lr_line(-0.1)
        with self.assertRaises(ValueError):
            lr_line(float("nan"))
        with self.assertRaises(ValueError):
            lr_line(float("inf"))

    # 拒否系: bool と数値以外は TypeError
    def test_bool_and_non_number_raise_type_error(self):
        with self.assertRaises(TypeError):
            lr_line(True)
        with self.assertRaises(TypeError):
            lr_line("0.0003")


if __name__ == "__main__":
    unittest.main()
