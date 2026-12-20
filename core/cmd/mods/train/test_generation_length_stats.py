"""generation_length_stats の単体試験。"""

import unittest

from generation_length_stats import length_histogram


class LengthHistogramTest(unittest.TestCase):
    # 正常系: 区間の下限ごとに件数を数え、キーを昇順で返すことを確認する。
    def test_counts_by_bin_lower_bound_in_ascending_order(self):
        # 長さは 25, 3, 12, 0, 19, 10 → 区間の下限は 20, 0, 10, 0, 10, 10
        texts = ["a" * 25, "b" * 3, "c" * 12, "d" * 0, "e" * 19, "f" * 10]
        result = length_histogram(texts, 10)
        self.assertEqual(result, {0: 2, 10: 3, 20: 1})
        self.assertEqual(list(result.keys()), sorted(result.keys()))

    # 境界: 区間の幅ちょうどの長さは次の区間に入ることを確認する。
    def test_boundary_length_goes_to_next_bin(self):
        result = length_histogram(["x" * 9, "y" * 10, "z" * 19, "w" * 20], 10)
        self.assertEqual(result, {0: 1, 10: 2, 20: 1})

    # 境界: 空の列は空の dict を返すことを確認する。
    def test_empty_list_returns_empty_dict(self):
        self.assertEqual(length_histogram([], 5), {})

    # 境界: bin_size が 1 のとき、長さごとに件数を数えることを確認する。
    def test_bin_size_one_counts_each_length(self):
        result = length_histogram(["", "a", "bb", "cc"], 1)
        self.assertEqual(result, {0: 1, 1: 1, 2: 2})

    # 境界: 空文字列は長さ 0 の区間に入ることを確認する。
    def test_empty_string_is_in_bin_zero(self):
        result = length_histogram([""], 7)
        self.assertEqual(result, {0: 1})

    # 正常系: 戻り値のキーは int、値は int であることを確認する。
    def test_keys_and_values_are_int(self):
        result = length_histogram(["abc", "defgh"], 2)
        for key, value in result.items():
            self.assertIsInstance(key, int)
            self.assertIsInstance(value, int)

    # 不正: bin_size が 0 以下なら ValueError になることを確認する。
    def test_bin_size_less_than_one_raises(self):
        with self.assertRaises(ValueError):
            length_histogram(["a"], 0)
        with self.assertRaises(ValueError):
            length_histogram(["a"], -3)

    # 不正: bin_size が int でない（bool を含む）なら ValueError になることを確認する。
    def test_bin_size_not_int_raises(self):
        with self.assertRaises(ValueError):
            length_histogram(["a"], 2.0)
        with self.assertRaises(ValueError):
            length_histogram(["a"], True)

    # 不正: texts が list でなければ TypeError になることを確認する。
    def test_texts_not_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            length_histogram("abc", 2)
        with self.assertRaises(TypeError):
            length_histogram(("abc",), 2)

    # 不正: texts に str 以外の要素があれば ValueError になることを確認する。
    def test_non_str_element_raises(self):
        with self.assertRaises(ValueError):
            length_histogram(["abc", 12], 2)
        with self.assertRaises(ValueError):
            length_histogram([None], 2)


if __name__ == "__main__":
    unittest.main()
