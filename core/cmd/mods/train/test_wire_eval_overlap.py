"""wire_eval_overlap の配信 op の試験です。"""

import unittest

from wire_eval_overlap import OP_NAME, run


class WireEvalOverlapTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_eval_overlap_op")

    def test_basic_overlap(self):
        # 一致する評価行の番号が入力順に返るか確かめる
        result = run({
            "train_lines": ["a", "b"],
            "eval_lines": ["x", "a", "y", "b"],
        })
        self.assertEqual(result, {"overlap_indices": [1, 3]})

    def test_no_overlap_returns_empty(self):
        # 一致が無ければ空の list を返すか確かめる
        result = run({"train_lines": ["a"], "eval_lines": ["b"]})
        self.assertEqual(result, {"overlap_indices": []})

    def test_whitespace_and_blank_lines_ignored(self):
        # 前後の空白は除き、空行は比較しないか確かめる
        result = run({
            "train_lines": ["  a  ", "   "],
            "eval_lines": ["a", "", "  "],
        })
        self.assertEqual(result, {"overlap_indices": [0]})

    def test_params_not_dict_raises_type_error(self):
        # params が dict でなければ TypeError にするか確かめる
        with self.assertRaises(TypeError):
            run([("train_lines", ["a"]), ("eval_lines", ["a"])])

    def test_missing_required_key_raises_value_error(self):
        # 必須キーが無ければ ValueError にするか確かめる
        with self.assertRaises(ValueError):
            run({"eval_lines": ["a"]})
        with self.assertRaises(ValueError):
            run({"train_lines": ["a"]})

    def test_non_list_input_raises_type_error(self):
        # list でない値は find_eval_overlap の TypeError のまま伝えるか確かめる
        with self.assertRaises(TypeError):
            run({"train_lines": "a", "eval_lines": ["a"]})

    def test_non_str_element_raises_type_error(self):
        # 要素が str でなければ TypeError のまま伝えるか確かめる
        with self.assertRaises(TypeError):
            run({"train_lines": ["a"], "eval_lines": ["a", 1]})


if __name__ == "__main__":
    unittest.main()
