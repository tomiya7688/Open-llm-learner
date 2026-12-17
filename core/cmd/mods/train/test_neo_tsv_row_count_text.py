# neo_tsv_row_count_text の試験。0 の「空」、正の行数の表記、負の拒否、型違い（bool を含む）を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_tsv_row_count_text import neo_tsv_row_count_text


# {"責務":{"NeoTsvRowCountTextTest":"TSV 行数の表示、0 の「空」、負と型の拒否を確かめる"},
#  "処理":["0 が「空」になることを確かめる","1 以上の値が「N 行」になることを確かめる","負の値が ValueError になることを確かめる","bool・float・str が TypeError になることを確かめる"]}
class NeoTsvRowCountTextTest(unittest.TestCase):
    # 正常: 0 は「空」
    def test_zero_is_empty(self):
        self.assertEqual(neo_tsv_row_count_text(0), "空")

    # 正常: 1 は「1 行」
    def test_one_row(self):
        self.assertEqual(neo_tsv_row_count_text(1), "1 行")

    # 正常: 3 は「3 行」（仕様の例）
    def test_three_rows(self):
        self.assertEqual(neo_tsv_row_count_text(3), "3 行")

    # 正常: 10 は「10 行」
    def test_ten_rows(self):
        self.assertEqual(neo_tsv_row_count_text(10), "10 行")

    # 正常: 桁が大きい値も数字のまま書く
    def test_large_count(self):
        self.assertEqual(neo_tsv_row_count_text(1234567), "1234567 行")

    # 正常: 数字と「行」の間は半角空白 1 個
    def test_space_before_unit(self):
        self.assertEqual(neo_tsv_row_count_text(42), "42 行")

    # 正常: 0 と 1 の境界で表記が変わる
    def test_boundary_between_zero_and_one(self):
        self.assertNotEqual(neo_tsv_row_count_text(0), neo_tsv_row_count_text(1))

    # 正常: 戻り値は str
    def test_returns_str(self):
        self.assertIsInstance(neo_tsv_row_count_text(5), str)

    # 異常: -1 は ValueError
    def test_negative_one_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_tsv_row_count_text(-1)

    # 異常: 大きな負の値は ValueError
    def test_large_negative_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_tsv_row_count_text(-100)

    # 異常: -2 も ValueError
    def test_negative_two_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_tsv_row_count_text(-2)

    # 拒否: bool の True は TypeError
    def test_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_tsv_row_count_text(True)

    # 拒否: float は TypeError
    def test_float_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_tsv_row_count_text(3.0)

    # 拒否: str は TypeError
    def test_str_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_tsv_row_count_text("3")

    # 拒否: None は TypeError
    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_tsv_row_count_text(None)

    # 拒否: list は TypeError
    def test_list_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_tsv_row_count_text([3])


if __name__ == "__main__":
    unittest.main()
