# neo_csv_header_check の試験。重複なし・重複あり・空の list・型違いを確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_csv_header_check import neo_csv_header_check


# {"責務":{"NeoCsvHeaderCheckTest":"CSV ヘッダの重複判定、空の list、型の拒否を確かめる"},
#  "処理":["重複のない列名が ok になることを確かめる","同じ列名があれば problems 付きで失敗することを確かめる","空の list が ValueError になることを確かめる","非 list・非 str の要素が TypeError になることを確かめる"]}
class NeoCsvHeaderCheckTest(unittest.TestCase):
    # 正常: 列名が一つだけなら ok
    def test_single_column_is_ok(self):
        self.assertEqual(neo_csv_header_check(["id"]), {"ok": True, "problems": []})

    # 正常: 重複のない複数の列名は ok
    def test_unique_columns_are_ok(self):
        self.assertTrue(neo_csv_header_check(["id", "text", "label"])["ok"])

    # 正常: 大文字小文字が違えば別の列名として ok
    def test_case_difference_is_ok(self):
        self.assertTrue(neo_csv_header_check(["Name", "name"])["ok"])

    # 正常: 空文字の列名が一つだけなら ok
    def test_single_empty_name_is_ok(self):
        self.assertTrue(neo_csv_header_check([""])["ok"])

    # 正常: 空白の違いは別の列名として ok
    def test_whitespace_difference_is_ok(self):
        self.assertTrue(neo_csv_header_check(["a", "a "])["ok"])

    # 正常: 問題なしの結果は problems が空
    def test_ok_result_has_empty_problems(self):
        self.assertEqual(neo_csv_header_check(["x", "y"])["problems"], [])

    # 正常: 多数の列名でも重複がなければ ok
    def test_many_unique_columns_are_ok(self):
        self.assertTrue(neo_csv_header_check([f"c{i}" for i in range(50)])["ok"])

    # 正常: 数字だけの列名でも重複がなければ ok
    def test_numeric_names_are_ok(self):
        self.assertTrue(neo_csv_header_check(["1", "2", "3"])["ok"])

    # 異常: 同じ列名が二つあれば重複として失敗
    def test_duplicate_is_invalid(self):
        self.assertEqual(neo_csv_header_check(["id", "id"]), {"ok": False, "problems": ["重複した列名"]})

    # 異常: 離れた位置の重複も検出する
    def test_non_adjacent_duplicate_is_invalid(self):
        self.assertFalse(neo_csv_header_check(["a", "b", "a"])["ok"])

    # 異常: 複数組の重複でも問題は一件
    def test_multiple_duplicates_report_one_problem(self):
        self.assertEqual(neo_csv_header_check(["a", "a", "b", "b"])["problems"], ["重複した列名"])

    # 異常: 空文字の列名が二つあれば重複
    def test_two_empty_names_is_invalid(self):
        self.assertFalse(neo_csv_header_check(["", ""])["ok"])

    # 異常: 空の list は ValueError
    def test_empty_list_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_csv_header_check([])

    # 拒否: tuple は TypeError
    def test_tuple_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_csv_header_check(("a", "b"))

    # 拒否: 要素に int を含むと TypeError
    def test_non_str_element_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_csv_header_check(["a", 1])

    # 拒否: str そのものは TypeError
    def test_str_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_csv_header_check("a,b")

    # 拒否: None は TypeError
    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_csv_header_check(None)


if __name__ == "__main__":
    unittest.main()
