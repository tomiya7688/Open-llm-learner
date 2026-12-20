# wire_agent_scope_list_check の試験（unittest）。正常系、型の誤り、欠落、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_agent_scope_list_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正常な scopes で neo_agent_scope_list_check と同じ結果になることを確かめる","scopes が無い、または文字列の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_agent_scope_list_check as wire
from neo_agent_scope_list_check import neo_agent_scope_list_check


class TestWireAgentScopeListCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: scopes=["project", "user"] は dict を返し、結果は neo_agent_scope_list_check と一致する
    def test_run_returns_dict_for_valid_scopes(self):
        result = wire.run({"scopes": ["project", "user"]})
        self.assertIsInstance(result, dict)
        self.assertEqual(result, neo_agent_scope_list_check(["project", "user"]))
        self.assertEqual(result, {"ok": True, "problems": []})

    # scopes が無い時は ValueError にする
    def test_run_raises_value_error_when_scopes_missing(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # scopes が文字列の時は ValueError にする
    def test_run_raises_value_error_when_scopes_is_str(self):
        with self.assertRaises(ValueError):
            wire.run({"scopes": "project"})

    # params が list の時は TypeError にする
    def test_run_raises_type_error_when_params_is_list(self):
        with self.assertRaises(TypeError):
            wire.run(["scopes"])

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_agent_scope_list_check_op")


if __name__ == "__main__":
    unittest.main()
