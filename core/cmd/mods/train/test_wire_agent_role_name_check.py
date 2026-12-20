# wire_agent_role_name_check の試験（unittest）。正常系、name の欠落・型の誤り、params の型の誤りを確かめる。
# {"責務":{"module":"wire_agent_role_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正しい役割名で判定結果の dict が返ることを確かめる","name が無い・数値の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_agent_role_name_check as wire


class TestWireAgentRoleNameCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 命名規則に合う役割名は dict で返り、ok が True になる
    def test_run_returns_dict_for_valid_name(self):
        result = wire.run({"name": "reviewer"})
        self.assertIsInstance(result, dict)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # name が無い時は ValueError にする
    def test_run_rejects_missing_name(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # name が数値の時は ValueError にする
    def test_run_rejects_numeric_name(self):
        with self.assertRaises(ValueError):
            wire.run({"name": 123})

    # params が list の時は TypeError にする
    def test_run_rejects_list_params(self):
        with self.assertRaises(TypeError):
            wire.run([])


if __name__ == "__main__":
    unittest.main()
