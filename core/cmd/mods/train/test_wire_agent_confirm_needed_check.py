# wire_agent_confirm_needed_check の試験（unittest）。正常系、必須引数の欠落、型の誤り、params の型の誤りを確かめる。
# {"責務":{"module":"wire_agent_confirm_needed_check.run の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["irreversible=True, approved=False の戻り値が dict であることを確かめる","irreversible が無い時に ValueError になることを確かめる","approved が文字列の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_agent_confirm_needed_check as wire


class TestWireAgentConfirmNeededCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 取り消せず未承認の時は dict を返す
    def test_run_returns_dict_for_irreversible_unapproved(self):
        result = wire.run({"irreversible": True, "approved": False})
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {"ok": False, "problems": ["承認が必要"]})

    # irreversible が無い時は ValueError にする
    def test_run_rejects_missing_irreversible(self):
        with self.assertRaises(ValueError):
            wire.run({"approved": False})

    # approved が文字列の時は ValueError にする
    def test_run_rejects_non_bool_approved(self):
        with self.assertRaises(ValueError):
            wire.run({"irreversible": True, "approved": "no"})

    # params が list の時は TypeError にする
    def test_run_rejects_list_params(self):
        with self.assertRaises(TypeError):
            wire.run([True, False])


if __name__ == "__main__":
    unittest.main()
