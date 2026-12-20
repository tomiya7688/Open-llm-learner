"""wire_model_param_check.run の単体試験。"""

import unittest

from wire_model_param_check import OP_NAME, run


class RunTest(unittest.TestCase):
    # 正常: params=1000000、limit=10000000 なら戻り値は dict で、上限以下なので ok になる。
    def test_returns_dict_for_valid_params(self):
        result = run({"params": 1000000, "limit": 10000000})
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常: 操作の名前は固定の文字列であること。
    def test_op_name_is_fixed(self):
        self.assertEqual(OP_NAME, "utility_model_param_check_op")

    # 副作用なし: 呼び出し側の dict は変更されないこと。
    def test_does_not_modify_caller_dict(self):
        src = {"params": 1000000, "limit": 10000000}
        run(src)
        self.assertEqual(src, {"params": 1000000, "limit": 10000000})

    # エラー: params の値（キー params）が無い時は ValueError。
    def test_missing_params_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"limit": 10000000})

    # エラー: limit が文字列の時は ValueError。
    def test_string_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"params": 1000000, "limit": "10000000"})

    # エラー: params 引数自体が list の時は TypeError。
    def test_list_argument_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([1000000, 10000000])


if __name__ == "__main__":
    unittest.main()
