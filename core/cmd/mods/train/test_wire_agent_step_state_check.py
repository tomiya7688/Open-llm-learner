# wire_agent_step_state_check の試験。正常系（state="running"）と、引数の誤りによる例外を確かめる。
import unittest

from wire_agent_step_state_check import OP_NAME, run


# {"責務":"wire_agent_step_state_check.run の正常系と例外を確かめる","処理":["state=running で dict が返ることを確かめる","state 無し・数値で ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"unittest の試験クラス"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と違う時"}}
class WireAgentStepStateCheckTest(unittest.TestCase):
    # 操作の名前が固定の文字列であることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_agent_step_state_check_op")

    # state="running" で dict が返ることを確かめる
    def test_running_returns_dict(self):
        result = run({"state": "running"})
        self.assertIsInstance(result, dict)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # state が無い時は ValueError になることを確かめる
    def test_missing_state_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # state が数値の時は ValueError になることを確かめる
    def test_numeric_state_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"state": 1})

    # params が list の時は TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([])


if __name__ == "__main__":
    unittest.main()
