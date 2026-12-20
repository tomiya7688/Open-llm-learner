"""wire_line_filter の配信 op の試験です。"""

import unittest

from wire_line_filter import OP_NAME, run


class WireLineFilterTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_line_filter_op")

    def test_basic_result(self):
        # 文字数の範囲内の行だけを残すか確かめる
        self.assertEqual(
            run({"lines": ["a", "abcd", "abcdefgh"], "min_chars": 2, "max_chars": 5}),
            {"lines": ["abcd"]},
        )

    def test_inclusive_bounds_and_order(self):
        # 上下限の行を含み、入力順を保つか確かめる
        self.assertEqual(
            run({"lines": ["xyz", "ab", "abc", "ab"], "min_chars": 2, "max_chars": 3}),
            {"lines": ["xyz", "ab", "abc", "ab"]},
        )

    def test_no_match_returns_empty_list(self):
        # 該当する行が無ければ空のリストを返すか確かめる
        self.assertEqual(
            run({"lines": ["a", "bb"], "min_chars": 5, "max_chars": 9}),
            {"lines": []},
        )

    def test_params_not_dict_raises_type_error(self):
        # params が dict でなければ TypeError にするか確かめる
        with self.assertRaises(TypeError):
            run([("lines", ["a"]), ("min_chars", 0), ("max_chars", 1)])

    def test_missing_required_key_raises_value_error(self):
        # 必須キーが一つでも無ければ ValueError にするか確かめる
        with self.assertRaises(ValueError):
            run({"min_chars": 0, "max_chars": 1})
        with self.assertRaises(ValueError):
            run({"lines": ["a"], "max_chars": 1})
        with self.assertRaises(ValueError):
            run({"lines": ["a"], "min_chars": 0})

    def test_invalid_value_propagates_type_error(self):
        # 値の型の誤りは filter_lines_by_length の TypeError をそのまま伝えるか確かめる
        with self.assertRaises(TypeError):
            run({"lines": "abc", "min_chars": 0, "max_chars": 1})

    def test_invalid_range_propagates_value_error(self):
        # min_chars が max_chars より大きい場合は ValueError をそのまま伝えるか確かめる
        with self.assertRaises(ValueError):
            run({"lines": ["a"], "min_chars": 3, "max_chars": 1})


if __name__ == "__main__":
    unittest.main()
