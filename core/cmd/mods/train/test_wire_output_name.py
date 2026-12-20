"""wire_output_name の配信 op の試験です。"""

import unittest

from wire_output_name import OP_NAME, run


class WireOutputNameTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_output_name_op")

    def test_valid_name_returns_none_problem(self):
        # 問題の無い保存名では problem が None になるか確かめる
        self.assertEqual(run({"name": "model_v1"}), {"problem": None})

    def test_invalid_name_returns_problem_text(self):
        # 禁止文字を含む保存名では問題の説明文が返るか確かめる
        result = run({"name": "a/b"})
        self.assertIsInstance(result["problem"], str)
        self.assertIn("/", result["problem"])

    def test_empty_name_returns_problem_text(self):
        # 空の保存名では問題の説明文が返るか確かめる
        self.assertEqual(run({"name": ""}), {"problem": "保存名が空です。"})

    def test_missing_name_raises_value_error(self):
        # name が無ければ ValueError にするか確かめる
        with self.assertRaises(ValueError):
            run({})

    def test_params_not_dict_raises_type_error(self):
        # params が dict でなければ TypeError にするか確かめる
        with self.assertRaises(TypeError):
            run(["name", "model_v1"])
        with self.assertRaises(TypeError):
            run("name")

    def test_non_str_name_raises_type_error(self):
        # name が str でなければ check_output_name の TypeError を伝えるか確かめる
        with self.assertRaises(TypeError):
            run({"name": 123})
