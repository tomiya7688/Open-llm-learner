"""number_group_ja.format_number_group_ja の単体試験。"""

import unittest

from number_group_ja import format_number_group_ja


class FormatNumberGroupJaTest(unittest.TestCase):
    # 正常: 3 桁以下の数は区切りを入れない。
    def test_short_numbers_have_no_separator(self):
        self.assertEqual(format_number_group_ja(0), "0")
        self.assertEqual(format_number_group_ja(7), "7")
        self.assertEqual(format_number_group_ja(999), "999")

    # 正常: 4 桁以上は下から 3 桁ごとにカンマを入れる。
    def test_groups_every_three_digits_from_the_right(self):
        self.assertEqual(format_number_group_ja(1000), "1,000")
        self.assertEqual(format_number_group_ja(1234), "1,234")
        self.assertEqual(format_number_group_ja(1234567), "1,234,567")

    # 境界: 桁数がちょうど 3 の倍数の時も先頭にカンマを付けない。
    def test_boundary_at_multiples_of_three_digits(self):
        self.assertEqual(format_number_group_ja(100000), "100,000")
        self.assertEqual(format_number_group_ja(1000000), "1,000,000")
        self.assertEqual(format_number_group_ja(999999), "999,999")

    # 負の数: 先頭に - を付け、桁区切りは絶対値に対して行う。
    def test_negative_numbers_keep_minus_sign(self):
        self.assertEqual(format_number_group_ja(-1), "-1")
        self.assertEqual(format_number_group_ja(-1234567), "-1,234,567")

    # 負の境界: 負の 3 桁以下は区切りなしで - のみ付く。
    def test_negative_boundary_short_number(self):
        self.assertEqual(format_number_group_ja(-999), "-999")
        self.assertEqual(format_number_group_ja(-1000), "-1,000")

    # 大きい数: 桁数が多くても同じ規則で区切る。
    def test_large_number(self):
        self.assertEqual(format_number_group_ja(123456789012), "123,456,789,012")

    # 型違い: bool は整数として扱わず TypeError にする。
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            format_number_group_ja(True)
        with self.assertRaises(TypeError):
            format_number_group_ja(False)

    # 型違い: 小数は TypeError にする（整数値の float も含む）。
    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            format_number_group_ja(1234.5)
        with self.assertRaises(TypeError):
            format_number_group_ja(1000.0)

    # 型違い: 文字列などの非整数も TypeError にする。
    def test_non_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            format_number_group_ja("1234")
        with self.assertRaises(TypeError):
            format_number_group_ja(None)


if __name__ == "__main__":
    unittest.main()
