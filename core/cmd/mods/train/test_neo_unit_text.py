"""neo_unit_text の試験。外部接続・ファイル書き込みは行わない。"""

import unittest

from neo_unit_text import unit_line


class UnitLineNormalTest(unittest.TestCase):
    """正常系の試験。"""

    def test_example_from_spec(self):
        # 仕様の例：1.5 秒と 57600 歩
        self.assertEqual(unit_line(1.5, 57600), "一歩 1.5 秒、一日 57600 歩")

    def test_integer_seconds_is_shown_with_one_decimal(self):
        # 整数の秒数も小数第 1 位で表示される
        self.assertEqual(unit_line(2, 43200), "一歩 2.0 秒、一日 43200 歩")


class UnitLineRejectTest(unittest.TestCase):
    """拒否系の試験。"""

    def test_zero_seconds_raises_value_error(self):
        # 秒数が 0 は ValueError
        with self.assertRaises(ValueError):
            unit_line(0.0, 57600)

    def test_negative_seconds_raises_value_error(self):
        # 負の秒数は ValueError
        with self.assertRaises(ValueError):
            unit_line(-1.0, 57600)

    def test_nan_seconds_raises_value_error(self):
        # NaN の秒数は ValueError
        with self.assertRaises(ValueError):
            unit_line(float("nan"), 57600)

    def test_zero_steps_raises_value_error(self):
        # 歩数が 0 は ValueError
        with self.assertRaises(ValueError):
            unit_line(1.5, 0)

    def test_float_steps_raises_type_error(self):
        # 歩数が float なら TypeError
        with self.assertRaises(TypeError):
            unit_line(1.5, 57600.0)

    def test_string_seconds_raises_type_error(self):
        # 秒数が文字列なら TypeError
        with self.assertRaises(TypeError):
            unit_line("1.5", 57600)

    def test_bool_steps_raises_type_error(self):
        # bool は歩数として受け付けない
        with self.assertRaises(TypeError):
            unit_line(1.5, True)


if __name__ == "__main__":
    unittest.main()
