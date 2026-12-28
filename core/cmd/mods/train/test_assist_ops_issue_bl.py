"""assist_ops_issue_bl モジュールの試験です。標準ライブラリの unittest を使います。"""

import unittest

from assist_ops_issue_bl import OPS, run_script_check


class RunScriptCheckTest(unittest.TestCase):
    """run_script_check の戻り値と例外を確認する試験です。"""

    def test_valid_request_returns_ok_result(self):
        # 正常な依頼が result キーの下に ok True の検査結果を返すことを確認します。
        result = run_script_check({"name": "luau", "source": "print(1)"})
        self.assertTrue(result["result"]["ok"])
        self.assertEqual(result["result"]["problems"], [])

    def test_unknown_name_returns_problem(self):
        # 未知の名前が ok False の問題として返り、例外にならないことを確認します。
        result = run_script_check({"name": "python", "source": "print(1)"})
        self.assertFalse(result["result"]["ok"])
        self.assertEqual(len(result["result"]["problems"]), 1)

    def test_empty_source_returns_problem(self):
        # 空の原文が問題として返ることを確認します。
        result = run_script_check({"name": "ruby", "source": ""})
        self.assertFalse(result["result"]["ok"])

    def test_result_has_only_result_key(self):
        # 戻り値が result キーだけを持つことを確認します。
        result = run_script_check({"name": "ruby", "source": "puts 1"})
        self.assertEqual(list(result.keys()), ["result"])

    def test_non_dict_params_raises_type_error(self):
        # params が dict でない時に TypeError になることを確認します。
        with self.assertRaises(TypeError):
            run_script_check(["luau", "print(1)"])

    def test_missing_keys_raise_value_error(self):
        # name や source が無い時に ValueError になり、不足の項目が示されることを確認します。
        with self.assertRaises(ValueError) as ctx:
            run_script_check({"name": "luau"})
        self.assertIn("source", str(ctx.exception))

    def test_missing_both_keys_names_both(self):
        # 両方の項目が無い時に、両方の名前が例外の文に含まれることを確認します。
        with self.assertRaises(ValueError) as ctx:
            run_script_check({})
        self.assertIn("name", str(ctx.exception))
        self.assertIn("source", str(ctx.exception))

    def test_non_string_source_raises_value_error(self):
        # 原文が文字列でない時に check_source の ValueError がそのまま出ることを確認します。
        with self.assertRaises(ValueError):
            run_script_check({"name": "luau", "source": 5})

    def test_ops_maps_operation_name(self):
        # OPS の操作名が run_script_check に対応することを確認します。
        self.assertIs(OPS["utility_script_check"], run_script_check)
        self.assertEqual(set(OPS.keys()), {"utility_script_check"})


if __name__ == "__main__":
    unittest.main()
