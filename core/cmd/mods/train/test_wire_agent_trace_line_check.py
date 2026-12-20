# wire_agent_trace_line_check の試験（unittest）。正常系、必須項目の欠落、型の誤り、params の不変を確かめる。
# {"責務":{"module":"wire_agent_trace_line_check.run を標準ライブラリの unittest で確かめる"},
#  "処理":["line=\"step 1: ok\" で例外が出ないことを確かめる","line が無い時に ValueError になることを確かめる","line が数値の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_agent_trace_line_check as wire


class TestWireAgentTraceLineCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: line="step 1: ok" で例外が出ず、判定結果の dict が返る
    def test_run_returns_dict_for_valid_line(self):
        result = wire.run({"line": "step 1: ok"})
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {"ok": True, "problems": []})

    # 必須の line が無い時は ValueError にする
    def test_run_without_line_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # line が数値の時は ValueError にする
    def test_run_with_numeric_line_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"line": 1})

    # params が list の時は TypeError にする
    def test_run_with_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["step 1: ok"])

    # 省略された時は空の dict とみなし、line が無いので ValueError にする
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 渡した params は呼び出し後も変わらない
    def test_run_does_not_mutate_params(self):
        params = {"line": "step 1: ok"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_agent_trace_line_check_op")


if __name__ == "__main__":
    unittest.main()
