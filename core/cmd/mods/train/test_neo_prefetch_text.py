"""neo_prefetch_text の試験。外部接続・ファイル書き込みは行わない。"""

import unittest

from neo_prefetch_text import hit_rate_line


class HitRateLineNormalTest(unittest.TestCase):
    """正常系の試験。"""

    def test_fraction_is_shown_as_one_decimal_percent(self):
        # 5/6 は 83.3% と表示される
        self.assertEqual(hit_rate_line(5 / 6), "先読みの的中率: 83.3%")

    def test_bounds_are_accepted(self):
        # 0.0 と 1.0 の両端は範囲内として受け付ける
        self.assertEqual(hit_rate_line(0.0), "先読みの的中率: 0.0%")
        self.assertEqual(hit_rate_line(1.0), "先読みの的中率: 100.0%")


class HitRateLineRejectTest(unittest.TestCase):
    """拒否系の試験。"""

    def test_above_one_raises_value_error(self):
        # 1.0 より大きい値は ValueError
        with self.assertRaises(ValueError):
            hit_rate_line(1.5)

    def test_negative_raises_value_error(self):
        # 負の値は ValueError
        with self.assertRaises(ValueError):
            hit_rate_line(-0.1)

    def test_nan_and_infinity_raise_value_error(self):
        # NaN と無限大は ValueError
        with self.assertRaises(ValueError):
            hit_rate_line(float("nan"))
        with self.assertRaises(ValueError):
            hit_rate_line(float("inf"))

    def test_string_raises_type_error(self):
        # 文字列は TypeError
        with self.assertRaises(TypeError):
            hit_rate_line("0.5")

    def test_bool_raises_type_error(self):
        # bool は的中率として受け付けない
        with self.assertRaises(TypeError):
            hit_rate_line(True)


if __name__ == "__main__":
    unittest.main()
