"""wire_search_terms の配信 op の試験です。"""

import unittest

from wire_search_terms import OP_NAME, run


class WireSearchTermsTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_search_terms_op")

    def test_normal_dedupes_in_first_seen_order(self):
        # 正常系: 重複が除かれ、初出の順序が保たれるか確かめる
        result = run({"terms": ["apple", "banana", "apple", "cherry", "banana"]})
        self.assertEqual(result, {"terms": ["apple", "banana", "cherry"]})

    def test_normal_empty_list(self):
        # 正常系: 空の列を渡すと空の結果になるか確かめる
        self.assertEqual(run({"terms": []}), {"terms": []})

    def test_normal_does_not_modify_input(self):
        # 正常系: 入力の list を書き換えないか確かめる
        terms = ["a", "a", "b"]
        run({"terms": terms})
        self.assertEqual(terms, ["a", "a", "b"])

    def test_missing_terms_raises_value_error(self):
        # 必須キー terms が無いと ValueError になるか確かめる
        with self.assertRaises(ValueError):
            run({})

    def test_missing_terms_with_other_keys_raises_value_error(self):
        # 他のキーがあっても terms が無ければ ValueError になるか確かめる
        with self.assertRaises(ValueError):
            run({"other": ["a"]})

    def test_non_dict_list_raises_type_error(self):
        # dict でない入力（list）は TypeError になるか確かめる
        with self.assertRaises(TypeError):
            run(["apple"])

    def test_non_dict_none_raises_type_error(self):
        # dict でない入力（None）は TypeError になるか確かめる
        with self.assertRaises(TypeError):
            run(None)

    def test_non_dict_str_raises_type_error(self):
        # dict でない入力（str）は TypeError になるか確かめる
        with self.assertRaises(TypeError):
            run("apple")


if __name__ == "__main__":
    unittest.main()
