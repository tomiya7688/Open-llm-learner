# 判断: 純粋関数の試験。副作用なし。

import unittest

from neo_data_label_count_text import neo_data_label_count_text


class TestNeoDataLabelCountText(unittest.TestCase):
    # 正常系: 0 はラベルなし、1 以上は「ラベル N 種」
    def test_zero_and_positive_counts(self):
        self.assertEqual(neo_data_label_count_text(0), "ラベルなし")
        self.assertEqual(neo_data_label_count_text(1), "ラベル 1 種")
        self.assertEqual(neo_data_label_count_text(12), "ラベル 12 種")

    # 範囲外: 負の値は ValueError
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_label_count_text(-1)

    # 型エラー: int 以外（bool・float・str を含む）は TypeError
    def test_non_int_raises_type_error(self):
        for bad in (True, False, 1.0, "3", None):
            with self.assertRaises(TypeError):
                neo_data_label_count_text(bad)


if __name__ == "__main__":
    unittest.main()
