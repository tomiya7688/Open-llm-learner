# wire_agent_tool_count_check の run の振る舞いを確かめる単体試験。
# {"責務":{"module":"run の正常系（dict の結果）と、入力の誤り（無い・文字列・list）での例外を確かめる"},
#  "処理":["tool_count=3, limit=8 で結果が dict で ok が True になることを確かめる","tool_count が無い時に ValueError になることを確かめる","limit が文字列の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "引数":{"なし":"unittest が実行する"},
#  "戻り値":{"型":"なし","内容":"unittest の結果"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"なし":"試験の失敗は unittest の失敗として報告される"}}
import unittest

from wire_agent_tool_count_check import OP_NAME, run


# {"責務":"wire_agent_tool_count_check.run の試験を集める","処理":["正常系を一つ試す","入力の誤りを三つ試す"],"引数":{"なし":"unittest が生成する"},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"試験の失敗は unittest の失敗として報告される"}}
class WireAgentToolCountCheckTest(unittest.TestCase):
    # 操作の名前が規定の文字列であることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_agent_tool_count_check_op")

    # 道具の数が上限以下の時、dict で ok が True の結果を返すことを確かめる
    def test_returns_dict_result(self):
        result = run({"tool_count": 3, "limit": 8})
        self.assertIsInstance(result, dict)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # tool_count が無い時に ValueError になることを確かめる
    def test_missing_tool_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"limit": 8})

    # limit が文字列の時に ValueError になることを確かめる
    def test_string_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"tool_count": 3, "limit": "8"})

    # params が list の時に TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([3, 8])


if __name__ == "__main__":
    unittest.main()
