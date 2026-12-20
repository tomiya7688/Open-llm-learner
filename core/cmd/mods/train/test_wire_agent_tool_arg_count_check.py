# 道具の引数の数の上限判定の配線（wire_agent_tool_arg_count_check）の単体試験。
# {"責務":"run の正常系と異常系（count 無し、limit が文字列、params が list）を確かめる","処理":["count=2, limit=6 で例外なく戻ることを確かめる","異常な入力で想定の例外が出ることを確かめる"],"引数":{"なし":"unittest から呼ばれる"},"戻り値":{"型":"なし","内容":"unittest の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"試験の失敗は AssertionError で示す"}}
import unittest

from wire_agent_tool_arg_count_check import run


class TestWireAgentToolArgCountCheck(unittest.TestCase):
    # {"責務":"正常系の戻り値を確かめる","処理":["count=2, limit=6 で run を呼ぶ","例外が出ないことと戻り値が dict であることを確かめる"],"引数":{"self":"unittest のケース"},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"失敗は AssertionError"}}
    def test_run_returns_result_for_valid_params(self):
        # 正常な入力では例外を出さず、判定結果の dict を返す
        result = run({"count": 2, "limit": 6})
        self.assertIsInstance(result, dict)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # {"責務":"count が無い時に ValueError になることを確かめる","処理":["limit だけを持つ params で run を呼ぶ","ValueError が出ることを確かめる"],"引数":{"self":"unittest のケース"},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"失敗は AssertionError"}}
    def test_run_raises_value_error_when_count_missing(self):
        # count が無い入力は必須項目の欠落として ValueError にする
        with self.assertRaises(ValueError):
            run({"limit": 6})

    # {"責務":"limit が文字列の時に ValueError になることを確かめる","処理":["limit を文字列にした params で run を呼ぶ","ValueError が出ることを確かめる"],"引数":{"self":"unittest のケース"},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"失敗は AssertionError"}}
    def test_run_raises_value_error_when_limit_is_str(self):
        # limit が int でない時は型違いとして ValueError にする
        with self.assertRaises(ValueError):
            run({"count": 2, "limit": "6"})

    # {"責務":"params が list の時に TypeError になることを確かめる","処理":["list を渡して run を呼ぶ","TypeError が出ることを確かめる"],"引数":{"self":"unittest のケース"},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"失敗は AssertionError"}}
    def test_run_raises_type_error_when_params_is_list(self):
        # dict 以外の params は呼び出し規格違反として TypeError にする
        with self.assertRaises(TypeError):
            run([("count", 2), ("limit", 6)])


if __name__ == "__main__":
    unittest.main()
