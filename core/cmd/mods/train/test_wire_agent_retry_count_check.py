# wire_agent_retry_count_check.run の正常系と異常系を確かめる単体試験。
# {"責務":"run が count を検査して結果を返すこと、および不正な params で例外を出すことを確かめる","処理":["count=2 で例外が出ず結果が返ることを確かめる","count 無し・count が文字列は ValueError、params が list は TypeError を確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"試験の失敗は unittest が報告する"}}
import unittest

from wire_agent_retry_count_check import run


# {"責務":"run の正常系と異常系を試験する","処理":["正常な count で結果が返ることを確かめる","不正な params の型と count の型・有無で例外が出ることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"unittest.TestCase の試験メソッドを提供する"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"試験の失敗は unittest が報告する"}}
class TestWireAgentRetryCountCheck(unittest.TestCase):
    # count=2 で例外が出ず、結果の dict が返ることを確かめる
    def test_count_two_returns_result(self):
        result = run({"count": 2})
        self.assertIsInstance(result, dict)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # count が無い時は ValueError になることを確かめる
    def test_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # count が文字列の時は ValueError になることを確かめる
    def test_string_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"count": "2"})

    # params が list の時は TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([{"count": 2}])


if __name__ == "__main__":
    unittest.main()
