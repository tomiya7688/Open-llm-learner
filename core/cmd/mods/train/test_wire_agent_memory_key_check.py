# wire_agent_memory_key_check の run を確かめる単体試験。
# {"責務":"run が key を受けて判定結果の dict を返すこと、不正な params で例外になることを確かめる","処理":["正しい key で dict が返ることを確かめる","key 無し・数値の key で ValueError になることを確かめる","list の params で TypeError になることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"unittest の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と違う時"}}
import unittest

from wire_agent_memory_key_check import OP_NAME, run


# {"責務":"wire_agent_memory_key_check.run の入出力と例外を確かめる","処理":"正常系と異常系の入力を渡し、結果と例外の型を照合する","引数":{},"戻り値":"なし","副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と違う時"}}
class TestWireAgentMemoryKeyCheck(unittest.TestCase):
    # 操作の名前が規定どおりであることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_agent_memory_key_check_op")

    # 正しい key では判定結果の dict が返ることを確かめる
    def test_valid_key_returns_dict(self):
        result = run({"key": "project_goal"})
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {"ok": True, "problems": []})

    # params を変更しないことを確かめる
    def test_params_not_mutated(self):
        params = {"key": "project_goal"}
        run(params)
        self.assertEqual(params, {"key": "project_goal"})

    # key が無い時は ValueError になることを確かめる
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # key が数値の時は ValueError になることを確かめる
    def test_numeric_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"key": 1})

    # params が list の時は TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run(["key"])


if __name__ == "__main__":
    unittest.main()
