# wire_agent_step_order_check の試験（unittest）。正常系、orders の欠落や型の誤り、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_agent_step_order_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正しい並びで dict が返ることを確かめる","orders が無い・文字列の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_agent_step_order_check as wire


class TestWireAgentStepOrderCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: orders=[1, 2, 3] は dict で返る
    def test_run_returns_dict_for_valid_orders(self):
        result = wire.run({"orders": [1, 2, 3]})
        self.assertIsInstance(result, dict)

    # orders が無い時は ValueError にする
    def test_run_without_orders_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # orders が文字列の時は ValueError にする
    def test_run_with_string_orders_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"orders": "123"})

    # params が list の時は TypeError にする
    def test_run_with_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1, 2, 3])

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_agent_step_order_check_op")


if __name__ == "__main__":
    unittest.main()
