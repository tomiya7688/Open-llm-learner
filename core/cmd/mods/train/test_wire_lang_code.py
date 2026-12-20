"""wire_lang_code の配信 op の試験です。"""

import unittest

from wire_lang_code import OP_NAME, run


class WireLangCodeTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_lang_code_op")

    def test_valid_code_returns_true(self):
        # 正しい形の言語コードで valid が True になるか確かめる
        self.assertEqual(run({"code": "ja"}), {"valid": True})
        self.assertEqual(run({"code": "en-US"}), {"valid": True})

    def test_invalid_code_returns_false(self):
        # 形が違う言語コードで valid が False になるか確かめる
        self.assertEqual(run({"code": "JA"}), {"valid": False})
        self.assertEqual(run({"code": "ja\n"}), {"valid": False})

    def test_params_not_dict_raises_type_error(self):
        # params が dict でなければ TypeError にするか確かめる
        with self.assertRaises(TypeError):
            run(["code", "ja"])

    def test_missing_required_key_raises_value_error(self):
        # 必須キー code が無ければ ValueError にするか確かめる
        with self.assertRaises(ValueError):
            run({})

    def test_non_str_code_raises_type_error(self):
        # code が str でなければ check_lang_code の TypeError をそのまま伝えるか確かめる
        with self.assertRaises(TypeError):
            run({"code": 1})


if __name__ == "__main__":
    unittest.main()
