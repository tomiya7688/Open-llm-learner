# wire_agent_scope_check の run の振る舞いを確かめる単体試験。
# {"責務":{"module":"run の正常系（dict の結果）と異常系（TypeError・ValueError）を確かめる"},
#  "処理":["正常な params で dict の結果が返ることを確かめる","target 無し・allowed が文字列・params が list の時の例外を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"なし":"試験の失敗は unittest の失敗として報告する"}}
import unittest

import wire_agent_scope_check


# {"責務":"wire_agent_scope_check.run の試験を集めるクラス","処理":["正常系と異常系の試験メソッドを持つ"],"引数":{},"戻り値":{"型":"なし","内容":"unittest.TestCase"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"各試験メソッドが失敗を報告する"}}
class TestWireAgentScopeCheck(unittest.TestCase):

    # 対象が許可一覧に含まれる時の結果が dict で返ることを確かめる
    def test_run_returns_dict_for_allowed_target(self):
        result = wire_agent_scope_check.run({"target": "docs", "allowed": ["docs", "src"]})
        self.assertIsInstance(result, dict)
        self.assertTrue(result["ok"])

    # target が無い時に ValueError になることを確かめる
    def test_missing_target_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_agent_scope_check.run({"allowed": ["docs"]})

    # allowed が文字列の時に ValueError になることを確かめる
    def test_allowed_as_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_agent_scope_check.run({"target": "docs", "allowed": "docs"})

    # params が list の時に TypeError になることを確かめる
    def test_params_as_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_agent_scope_check.run([])


if __name__ == "__main__":
    unittest.main()
