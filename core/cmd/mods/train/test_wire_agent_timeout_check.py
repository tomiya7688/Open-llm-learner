"""wire_agent_timeout_check.run の単体試験。"""

import unittest

from wire_agent_timeout_check import OP_NAME, run


class WireAgentTimeoutCheckTest(unittest.TestCase):
    # 操作の名前は固定の文字列であること。
    def test_op_name_is_fixed(self):
        self.assertEqual(OP_NAME, "utility_agent_timeout_check_op")

    # 正常: 有効な seconds と limit で dict が返ること。
    def test_returns_dict_for_valid_params(self):
        result = run({"seconds": 30.0, "limit": 600.0})
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常: 呼び出し元の params は変更されないこと。
    def test_does_not_modify_caller_params(self):
        params = {"seconds": 30.0, "limit": 600.0}
        run(params)
        self.assertEqual(params, {"seconds": 30.0, "limit": 600.0})

    # 異常: seconds が無い時は ValueError。
    def test_missing_seconds_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"limit": 600.0})

    # 異常: limit が文字列の時は ValueError。
    def test_string_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"seconds": 30.0, "limit": "600"})

    # 異常: params が list の時は TypeError。
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([30.0, 600.0])


if __name__ == "__main__":
    unittest.main()
