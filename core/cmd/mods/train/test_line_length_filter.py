"""line_length_filter の単体試験。

範囲内の絞り込み、境界値、入力順、不正な型と値の例外を確かめる。
"""

import unittest

from line_length_filter import filter_lines_by_length


class FilterLinesByLengthTest(unittest.TestCase):
    # 文字数が範囲内の行だけを残すことを確かめる。
    def test_keeps_only_lines_in_range(self):
        lines = ["", "ab", "abc", "abcdef", "abcdefgh"]
        self.assertEqual(filter_lines_by_length(lines, 2, 6), ["ab", "abc", "abcdef"])

    # 下限と上限ちょうどの行は残ることを確かめる。
    def test_bounds_are_inclusive(self):
        lines = ["a", "ab", "abc"]
        self.assertEqual(filter_lines_by_length(lines, 1, 1), ["a"])
        self.assertEqual(filter_lines_by_length(lines, 2, 3), ["ab", "abc"])

    # 入力の順序が保たれることを確かめる。
    def test_preserves_input_order(self):
        lines = ["ccc", "a", "bb", "dddd", "ee"]
        self.assertEqual(filter_lines_by_length(lines, 2, 3), ["ccc", "bb", "ee"])

    # 該当が無ければ空のリストを返すことを確かめる。
    def test_returns_empty_when_nothing_matches(self):
        self.assertEqual(filter_lines_by_length(["abc"], 5, 9), [])
        self.assertEqual(filter_lines_by_length([], 0, 10), [])

    # 空文字列は長さ 0 として扱われることを確かめる。
    def test_empty_string_has_length_zero(self):
        self.assertEqual(filter_lines_by_length(["", "a"], 0, 0), [""])

    # 入力の list を変更しないことを確かめる。
    def test_does_not_mutate_input(self):
        lines = ["a", "abc", "abcdef"]
        original = list(lines)
        filter_lines_by_length(lines, 2, 4)
        self.assertEqual(lines, original)

    # 戻り値が入力と別の新しいリストであることを確かめる。
    def test_returns_new_list(self):
        lines = ["abc"]
        result = filter_lines_by_length(lines, 0, 10)
        self.assertIsNot(result, lines)

    # min_chars が max_chars より大きい場合は ValueError になることを確かめる。
    def test_min_greater_than_max_raises_value_error(self):
        with self.assertRaises(ValueError):
            filter_lines_by_length(["a"], 5, 2)

    # 負の値は ValueError になることを確かめる。
    def test_negative_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            filter_lines_by_length(["a"], -1, 3)
        with self.assertRaises(ValueError):
            filter_lines_by_length(["a"], 0, -1)

    # lines が list でない場合は TypeError になることを確かめる。
    def test_non_list_lines_raise_type_error(self):
        with self.assertRaises(TypeError):
            filter_lines_by_length("abc", 0, 10)
        with self.assertRaises(TypeError):
            filter_lines_by_length(("a",), 0, 10)

    # 要素が str でない場合は TypeError になることを確かめる。
    def test_non_str_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            filter_lines_by_length(["a", 1], 0, 10)
        with self.assertRaises(TypeError):
            filter_lines_by_length([None], 0, 10)

    # min_chars / max_chars が int でない場合（bool 含む）は TypeError になることを確かめる。
    def test_non_int_bounds_raise_type_error(self):
        with self.assertRaises(TypeError):
            filter_lines_by_length(["a"], 1.0, 3)
        with self.assertRaises(TypeError):
            filter_lines_by_length(["a"], 0, "3")
        with self.assertRaises(TypeError):
            filter_lines_by_length(["a"], True, 3)
        with self.assertRaises(TypeError):
            filter_lines_by_length(["a"], 0, False)


if __name__ == "__main__":
    unittest.main()
