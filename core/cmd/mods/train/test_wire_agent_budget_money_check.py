# wire_agent_budget_money_check の試験（unittest）。正常系、value 無し、params の型の誤り、文字列の value を確かめる。
# {"責務":{"module":"wire_agent_budget_money_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["value=5.0 で戻り値が返り例外が出ないことを確かめる","value 無しで ValueError になることを確かめる","params が list など dict 以外で TypeError になることを確かめる","value が文字列の時に ValueError か TypeError になることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_agent_budget_money_check as wire


class TestWireAgentBudgetMoneyCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: value=5.0 で戻り値が返り、例外が出ない
    def test_run_returns_result_for_valid_value(self):
        result = wire.run({"value": 5.0})
        self.assertIsInstance(result, dict)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # value が無い時は ValueError にする
    def test_run_without_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # params が list の時は TypeError にする
    def test_run_with_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1.0])

    # value が文字列の時は、neo 側の検査により ValueError か TypeError になる
    def test_run_with_string_value_raises_value_or_type_error(self):
        with self.assertRaises((ValueError, TypeError)):
            wire.run({"value": "5.0"})

    # OP_NAME の値が規定の名前と一致する
    def test_op_name(self):
        self.assertEqual(wire.OP_NAME, "utility_agent_budget_money_check_op")


if __name__ == "__main__":
    unittest.main()
