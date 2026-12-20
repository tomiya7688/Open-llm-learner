# wire_agent_step_name_check の run を確かめる単体試験。
# {"責務":{"module":"run の正常系（dict を返す）と、params・name の不正時の例外を確かめる"},
#  "処理":["name=\"要約する\" で dict が返ることを確かめる","name 無しで ValueError","name が数値で ValueError","params が list で TypeError"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest のテストケースを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"なし":"試験の失敗は unittest が報告する"}}
import unittest

from wire_agent_step_name_check import run


# {"責務":"wire_agent_step_name_check.run の振る舞いを確かめる試験クラス","処理":["正常系で dict が返ることを確かめる","不正な params・name で例外が出ることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"unittest.TestCase"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"各試験メソッドが失敗を報告する"}}
class TestWireAgentStepNameCheck(unittest.TestCase):
    # 正常な name で dict が返ることを確かめる
    def test_returns_dict_for_valid_name(self):
        result = run({"name": "要約する"})
        self.assertIsInstance(result, dict)

    # name が無い時は ValueError になることを確かめる
    def test_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # name が数値の時は ValueError になることを確かめる
    def test_numeric_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"name": 1})

    # params が list の時は TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([])


if __name__ == "__main__":
    unittest.main()
