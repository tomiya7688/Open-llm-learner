# wire_agent_output_size_check.run の試験。正常系（dict を返す）と、入力の検査（ValueError・TypeError）を確かめる。
# {"責務":{"module":"wire_agent_output_size_check.run の入出力の規格を試験する"},
#  "処理":["text を持つ params で dict が返ることを確かめる","text が無い・数値の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験ケースを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"補足":"試験の失敗は unittest が報告する"}}
import unittest

from wire_agent_output_size_check import OP_NAME, run


# {"責務":"wire_agent_output_size_check.run の正常系と入力検査を試験する","処理":["正常な text で dict を確かめる","不正な params で例外の型を確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"失敗は unittest が報告する"}}
class TestWireAgentOutputSizeCheck(unittest.TestCase):
    # 操作の名前が規格どおりであることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_agent_output_size_check_op")

    # text を持つ params で、結果が dict として返ることを確かめる
    def test_returns_dict_for_text(self):
        result = run({"text": "出力の例"})
        self.assertIsInstance(result, dict)

    # params を変更しないことを確かめる
    def test_params_not_mutated(self):
        params = {"text": "出力の例"}
        run(params)
        self.assertEqual(params, {"text": "出力の例"})

    # text が無い時は ValueError になることを確かめる
    def test_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # text が数値の時は ValueError になることを確かめる
    def test_numeric_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"text": 123})

    # params が list の時は TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([])


if __name__ == "__main__":
    unittest.main()
