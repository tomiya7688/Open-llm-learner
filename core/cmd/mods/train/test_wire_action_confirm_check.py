# wire_action_confirm_check の run を検査する unittest。
# {"責務":{"module":"run の正常系（dict 結果）と異常系（ValueError・TypeError）を確かめる"},
#  "処理":["action=delete で dict が返ることを確かめる","action 無し・数値の action で ValueError になることを確かめる","params が list の時 TypeError になることを確かめる"],
#  "引数":{"なし":"unittest から実行される"},
#  "戻り値":{"型":"なし","内容":"テストの結果を unittest が報告する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"期待と異なる結果の時"}}
import unittest

from wire_action_confirm_check import run


# {"責務":"run の入出力の規格を確かめる","処理":["正常な action で dict を確かめる","不正な params で例外の型を確かめる"],"引数":{"なし":"unittest.TestCase の規格に従う"},"戻り値":{"型":"なし","内容":"各テストメソッドを実行する"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
class TestWireActionConfirmCheck(unittest.TestCase):
    # 正常な action で、判定結果の dict が返ることを確かめる
    def test_run_returns_dict_for_action(self):
        result = run({"action": "delete"})
        self.assertIsInstance(result, dict)

    # action が無い時は ValueError になることを確かめる
    def test_missing_action_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # action が数値の時は ValueError になることを確かめる
    def test_non_str_action_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"action": 1})

    # params が list の時は TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([])


if __name__ == "__main__":
    unittest.main()
