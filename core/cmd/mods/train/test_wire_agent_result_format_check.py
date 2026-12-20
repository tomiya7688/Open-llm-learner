# wire_agent_result_format_check の試験。正常系（fmt="markdown"）と、params の誤り（fmt 無し・数値・list）を確かめる。
# {"責務":{"module":"wire_agent_result_format_check.run の戻り値と例外を確かめる unittest"},
#  "処理":["fmt=\"markdown\" で例外が出ず戻り値が返ることを確かめる","fmt 無しで ValueError になることを確かめる","fmt が数値で ValueError になることを確かめる","params が list で TypeError になることを確かめる"],
#  "引数":{"なし":"unittest から実行される"},
#  "戻り値":{"型":"なし","内容":"unittest の結果"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"なし":"試験の失敗は unittest の失敗として報告される"}}
import unittest

from wire_agent_result_format_check import OP_NAME, run


class TestWireAgentResultFormatCheck(unittest.TestCase):
    # {"責務":"正常系と異常系の run の振る舞いを確かめる","処理":["各試験で run を呼び、戻り値または例外を確かめる"],"引数":{"self":"unittest のインスタンス"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"期待と違う時は unittest の失敗"}}

    # 操作の名前が規格どおりであることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_agent_result_format_check_op")

    # fmt="markdown" で例外が出ず、戻り値が返ることを確かめる
    def test_markdown_returns_without_error(self):
        result = run({"fmt": "markdown"})
        self.assertIsNotNone(result)

    # fmt が無い時は ValueError になることを確かめる
    def test_missing_fmt_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # fmt が数値の時は ValueError になることを確かめる
    def test_numeric_fmt_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"fmt": 1})

    # params が list の時は TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([])


if __name__ == "__main__":
    unittest.main()
