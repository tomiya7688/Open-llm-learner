"""assist_ops_issue_bn モジュールの試験です。標準ライブラリの unittest を使います。"""

import unittest

from assist_ops_issue_bn import OPS, run_image_input_check


def _params(**overrides):
    """正常な操作の入力に上書きを加えた dict を返します。"""
    # 既定値は全項目が規則を満たす組み合わせです。
    params = {"prompt": "a red fox", "width": 512, "height": 512, "steps": 20, "cfg": 7.0}
    params.update(overrides)
    return params


class RunImageInputCheckTest(unittest.TestCase):
    """run_image_input_check の戻り値と例外を確認する試験です。"""

    def test_valid_params_return_ok_result(self):
        # 正常な入力が result キーの下に ok True の検査結果を返すことを確認します。
        out = run_image_input_check(_params())
        self.assertTrue(out["result"]["ok"])
        self.assertEqual(out["result"]["normalized"]["width"], 512)

    def test_invalid_values_are_reported_not_raised(self):
        # 規則を外れた値が例外ではなく problems に記録されることを確認します。
        out = run_image_input_check(_params(width=515))
        self.assertFalse(out["result"]["ok"])
        self.assertEqual(out["result"]["normalized"]["width"], 512)

    def test_output_has_only_result_key(self):
        # 戻り値が result キーだけを持つことを確認します。
        out = run_image_input_check(_params())
        self.assertEqual(set(out.keys()), {"result"})

    def test_non_dict_params_raise_type_error(self):
        # dict でない入力が TypeError になることを確認します。
        with self.assertRaisesRegex(TypeError, "dict"):
            run_image_input_check(["prompt", 512])

    def test_missing_key_raises_value_error_with_name(self):
        # 足りない項目の名前が ValueError の日本語メッセージに含まれることを確認します。
        params = _params()
        del params["steps"]
        with self.assertRaisesRegex(ValueError, "steps"):
            run_image_input_check(params)

    def test_all_missing_keys_are_listed(self):
        # 複数の項目が無い時、すべての名前がメッセージに並ぶことを確認します。
        with self.assertRaisesRegex(ValueError, "prompt.*cfg"):
            run_image_input_check({"width": 512})

    def test_ops_registers_utility_name(self):
        # OPS が utility_image_input_check の名前で run_image_input_check を登録することを確認します。
        self.assertEqual(list(OPS.keys()), ["utility_image_input_check"])
        self.assertIs(OPS["utility_image_input_check"], run_image_input_check)

    def test_bool_value_propagates_value_error(self):
        # bool の値が check_input の ValueError としてそのまま伝わることを確認します。
        with self.assertRaises(ValueError):
            run_image_input_check(_params(steps=True))


if __name__ == "__main__":
    unittest.main()
