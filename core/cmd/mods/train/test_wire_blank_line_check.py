# wire_blank_line_check.run の正常系と、入力の誤りに対する例外を確かめる unittest。
# {"責務":"run が params を正しく検査し、blank_line_check の結果を返すことを確かめる","処理":["正常な lines で結果の形を確かめる","キー無しは ValueError","要素が数値の list は ValueError","params が list は TypeError"],"引数":{},"戻り値":{"型":"なし","内容":"unittest のテストクラスを提供する"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{}}
import unittest

from wire_blank_line_check import OP_NAME, run


# {"責務":"wire_blank_line_check.run の振る舞いを確かめるテストをまとめる","処理":["正常系で ok・blank・ratio_text を確かめる","異常系で ValueError と TypeError を確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"unittest.TestCase の派生クラス"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{}}
class WireBlankLineCheckTest(unittest.TestCase):
    # 操作の名前が規格どおりであることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_blank_line_check_op")

    # 正常な値で結果の dict が返り、空行が 1 件・33% と数えられることを確かめる
    def test_normal_lines_returns_result(self):
        result = run({"lines": ["本文", "", "続き"]})
        self.assertIsInstance(result, dict)
        self.assertFalse(result["ok"])
        self.assertEqual(result["blank"], 1)
        self.assertEqual(result["ratio_text"], "33%")

    # 呼び出し元の dict と list が変更されないことを確かめる
    def test_params_not_modified(self):
        lines = ["本文", "", "続き"]
        params = {"lines": lines}
        run(params)
        self.assertEqual(params, {"lines": ["本文", "", "続き"]})
        self.assertEqual(lines, ["本文", "", "続き"])

    # 省略時は空の dict として扱われ、lines が無いので ValueError になることを確かめる
    def test_omitted_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            run()

    # キー lines が無い時は ValueError になることを確かめる
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # 要素が数値の list は ValueError になることを確かめる
    def test_non_str_element_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"lines": ["本文", 1]})

    # params が list の時は TypeError になることを確かめる
    def test_params_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            run(["lines"])


if __name__ == "__main__":
    unittest.main()
