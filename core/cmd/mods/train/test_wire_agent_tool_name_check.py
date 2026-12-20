# wire_agent_tool_name_check の run を検査する単体試験（unittest）。
# {"責務":{"module":"run の正常系（判定結果の dict）と異常系（ValueError・TypeError）を確かめる"},
#  "処理":["name=\"read_file\" で dict が返ることを確かめる","name が無い時は ValueError になることを確かめる","name が数値の時は ValueError になることを確かめる","params が list の時は TypeError になることを確かめる"],
#  "引数":{"なし":"unittest から実行される"},
#  "戻り値":{"型":"なし","内容":"unittest の結果を標準出力に出す"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"なし":"試験の失敗は unittest の失敗として報告する"}}
import unittest

from wire_agent_tool_name_check import OP_NAME, run


# {"責務":"wire_agent_tool_name_check.run の挙動を試験する","処理":"正常系と異常系を個別のテストメソッドで確かめる","引数":{},"戻り値":{"型":"なし","内容":"unittest の試験を実行する"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"試験の失敗は assert で報告する"}}
class WireAgentToolNameCheckTest(unittest.TestCase):
    # 操作の名前が固定の文字列であることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_agent_tool_name_check_op")

    # name="read_file" の時、判定結果の dict が返ることを確かめる
    def test_valid_name_returns_dict(self):
        result = run({"name": "read_file"})
        self.assertIsInstance(result, dict)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # name が無い時は ValueError になることを確かめる
    def test_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # name が数値の時は ValueError になることを確かめる
    def test_numeric_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"name": 123})

    # params が list の時は TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run(["read_file"])


if __name__ == "__main__":
    unittest.main()
