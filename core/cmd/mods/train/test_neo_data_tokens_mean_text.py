# 判断: 純粋関数の試験。副作用なし。

import unittest

from neo_data_tokens_mean_text import neo_data_tokens_mean_text


class TestNeoDataTokensMeanText(unittest.TestCase):
    # 正常系: 小数第1位までの表示になる
    def test_formats_one_decimal(self):
        self.assertEqual(neo_data_tokens_mean_text(12.345), "平均 12.3 トークン")
        self.assertEqual(neo_data_tokens_mean_text(7.0), "平均 7.0 トークン")

    # 境界: 0 は受け付け、整数も数値として扱う
    def test_zero_and_int_are_accepted(self):
        self.assertEqual(neo_data_tokens_mean_text(0.0), "平均 0.0 トークン")
        self.assertEqual(neo_data_tokens_mean_text(3), "平均 3.0 トークン")

    # 境界: 負の値と NaN は ValueError
    def test_negative_and_nan_raise_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_tokens_mean_text(-0.1)
        with self.assertRaises(ValueError):
            neo_data_tokens_mean_text(float("nan"))

    # 型エラー: 数値以外（bool を含む）は TypeError
    def test_non_number_raises_type_error(self):
        for bad in ("1.0", None, True, [1.0]):
            with self.assertRaises(TypeError):
                neo_data_tokens_mean_text(bad)


if __name__ == "__main__":
    unittest.main()
