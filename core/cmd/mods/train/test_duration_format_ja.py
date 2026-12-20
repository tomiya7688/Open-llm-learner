"""format_duration_ja の試験。

正常系・境界値・不正な値（ValueError / TypeError）を確かめる。
標準ライブラリの unittest のみを使う。
"""

import math
import unittest

from duration_format_ja import format_duration_ja


class FormatDurationJaTest(unittest.TestCase):
    # 0 秒は「0秒」と表記されることを確かめる。
    def test_zero_seconds(self):
        self.assertEqual(format_duration_ja(0), "0秒")

    # 1 秒未満の小数は切り捨てられ、0 秒になることを確かめる。
    def test_fraction_is_truncated_to_zero(self):
        self.assertEqual(format_duration_ja(0.5), "0秒")

    # 小数部は切り捨てられ、整数部だけが表記されることを確かめる。
    def test_float_is_truncated(self):
        self.assertEqual(format_duration_ja(1.9), "1秒")

    # 分の境界（59 秒と 60 秒）を確かめる。
    def test_minute_boundary(self):
        self.assertEqual(format_duration_ja(59), "59秒")
        self.assertEqual(format_duration_ja(60), "1分")

    # 時間の境界（3599 秒と 3600 秒）を確かめる。
    def test_hour_boundary(self):
        self.assertEqual(format_duration_ja(3599), "59分59秒")
        self.assertEqual(format_duration_ja(3600), "1時間")

    # 日の境界（86400 秒）を確かめる。
    def test_day_boundary(self):
        self.assertEqual(format_duration_ja(86400), "1日")

    # 0 の単位は省かれ、残りの単位だけが連結されることを確かめる。
    def test_zero_units_are_omitted(self):
        self.assertEqual(format_duration_ja(90061), "1日1時間1分1秒")
        self.assertEqual(format_duration_ja(3661), "1時間1分1秒")

    # 全ての単位が使われる場合の例（1日2時間3分4秒）を確かめる。
    def test_all_units(self):
        self.assertEqual(format_duration_ja(93784), "1日2時間3分4秒")

    # 大きな日数でも日の単位で連結されることを確かめる。
    def test_large_value(self):
        self.assertEqual(format_duration_ja(400 * 86400), "400日")

    # 負の値は ValueError になることを確かめる。
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            format_duration_ja(-1)

    # NaN・無限大は ValueError になることを確かめる。
    def test_non_finite_raises_value_error(self):
        for bad in (math.nan, math.inf, -math.inf):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    format_duration_ja(bad)

    # 文字列・None・bool は TypeError になることを確かめる。
    def test_wrong_type_raises_type_error(self):
        for bad in ("60", None, True):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    format_duration_ja(bad)


if __name__ == "__main__":
    unittest.main()
