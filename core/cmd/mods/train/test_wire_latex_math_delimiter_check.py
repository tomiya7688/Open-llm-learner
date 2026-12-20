# wire_latex_math_delimiter_check の run の振る舞いを確かめる単体試験（unittest）。
# {"責務":{"テスト":"run の戻り値の型、text 欠落時の ValueError、params の型違い時の TypeError を確かめる"},
#  "処理":["正しい \"$x^2$\" と不一致の \"$x^2\" の両方で dict が返ることを確かめる","text 欠落と非文字列で ValueError になることを確かめる","params が list の時 TypeError になることを確かめる"],
#  "引数":{"なし":"unittest から実行する"},
#  "戻り値":{"型":"なし","内容":"unittest の結果"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"なし":"試験の失敗は unittest の結果として報告する"}}
import unittest

from wire_latex_math_delimiter_check import OP_NAME, run


# {"責務":"run の入出力と例外の規格を確かめる試験の集まり","処理":["戻り値の型、欠落、型違いの例外を個別に確かめる"],"引数":{"なし":"unittest が生成する"},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"各試験が失敗時に報告する"}}
class WireLatexMathDelimiterCheckTest(unittest.TestCase):
    # 操作の名前が規格どおりであることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_latex_math_delimiter_check_op")

    # 対応している式と対応していない式の両方で、戻り値が dict になることを確かめる
    def test_returns_dict_for_matched_and_unmatched(self):
        self.assertIsInstance(run({"text": "$x^2$"}), dict)
        self.assertIsInstance(run({"text": "$x^2"}), dict)

    # text が無い時は ValueError になることを確かめる
    def test_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # text が文字列でない時も ValueError になることを確かめる
    def test_non_string_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"text": 1})

    # params が list の時は TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([])

    # 省略された params は空の dict とみなされ、text 欠落の ValueError になることを確かめる
    def test_omitted_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            run()

    # 呼び出し元の params が変更されないことを確かめる
    def test_params_not_mutated(self):
        params = {"text": "$x^2$"}
        run(params)
        self.assertEqual(params, {"text": "$x^2$"})


if __name__ == "__main__":
    unittest.main()
