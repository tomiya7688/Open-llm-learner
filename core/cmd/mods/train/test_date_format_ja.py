"""format_date_ja の単体試験。

正常系、閏年、月末、範囲外の ValueError、bool を含む TypeError を確かめる。
"""

import unittest

from date_format_ja import format_date_ja


# {"責務": "format_date_ja の振る舞いを単体で確かめる", "処理": "正常系・閏年・月末・範囲外・型違いの各ケースを assert する", "引数": "なし（unittest が起動する）", "戻り値": "なし", "エラー": "期待と異なれば AssertionError", "補足": "純粋関数のため外部状態は使わない"}
class FormatDateJaTest(unittest.TestCase):
    # 正常系: 設計書の例どおりの表記になることを確かめる。
    def test_basic_format(self):
        self.assertEqual(format_date_ja(2026, 12, 20), "2026年12月20日")

    # 正常系: 月と日は 0 埋めせず一桁のまま出す。
    def test_no_zero_padding(self):
        self.assertEqual(format_date_ja(2026, 1, 5), "2026年1月5日")

    # 閏年: 2 月 29 日は 4 で割り切れる年に有効。
    def test_leap_year_feb_29_is_valid(self):
        self.assertEqual(format_date_ja(2024, 2, 29), "2024年2月29日")

    # 閏年: 100 で割り切れて 400 で割り切れない年は平年。
    def test_century_non_leap_year_rejects_feb_29(self):
        with self.assertRaises(ValueError):
            format_date_ja(1900, 2, 29)

    # 閏年: 400 で割り切れる年は閏年。
    def test_400_multiple_is_leap_year(self):
        self.assertEqual(format_date_ja(2000, 2, 29), "2000年2月29日")

    # 月末: 平年の 2 月は 28 日が最終日。
    def test_february_last_day_non_leap(self):
        self.assertEqual(format_date_ja(2026, 2, 28), "2026年2月28日")
        with self.assertRaises(ValueError):
            format_date_ja(2026, 2, 29)

    # 月末: 30 日の月と 31 日の月で最終日が異なることを確かめる。
    def test_month_end_lengths(self):
        self.assertEqual(format_date_ja(2026, 4, 30), "2026年4月30日")
        with self.assertRaises(ValueError):
            format_date_ja(2026, 4, 31)
        self.assertEqual(format_date_ja(2026, 12, 31), "2026年12月31日")

    # 範囲外: 月が 0 や 13 なら ValueError。
    def test_month_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            format_date_ja(2026, 0, 1)
        with self.assertRaises(ValueError):
            format_date_ja(2026, 13, 1)

    # 範囲外: 日が 0 や、その月の日数を超えれば ValueError。
    def test_day_and_year_out_of_range_raise_value_error(self):
        with self.assertRaises(ValueError):
            format_date_ja(2026, 12, 0)
        with self.assertRaises(ValueError):
            format_date_ja(2026, 12, 32)
        with self.assertRaises(ValueError):
            format_date_ja(0, 1, 1)

    # 型違い: bool は int の部分型だが TypeError にする。
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            format_date_ja(True, 1, 1)
        with self.assertRaises(TypeError):
            format_date_ja(2026, False, 1)
        with self.assertRaises(TypeError):
            format_date_ja(2026, 1, True)

    # 型違い: 文字列や小数などの int 以外は TypeError。
    def test_non_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            format_date_ja("2026", 1, 1)
        with self.assertRaises(TypeError):
            format_date_ja(2026, 1.0, 1)
        with self.assertRaises(TypeError):
            format_date_ja(2026, 1, None)


if __name__ == "__main__":
    unittest.main()
