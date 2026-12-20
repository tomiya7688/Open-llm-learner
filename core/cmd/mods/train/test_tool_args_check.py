"""tool_args_check.check_tool_args の単体試験。

標準ライブラリの unittest のみを使う。
"""

import unittest

from tool_args_check import check_tool_args


# テスト用のツール定義。必須と任意の両方を含む。
SCHEMA = {
    "required": {"path": "str", "count": "int"},
    "optional": {"ratio": "float", "verbose": "bool", "tags": "list"},
}


class CheckToolArgsTest(unittest.TestCase):
    # 正常な引数（必須のみ、任意を含む場合）は ok になる。
    def test_valid_args_pass(self):
        result = check_tool_args({"path": "a.txt", "count": 3}, SCHEMA)
        self.assertEqual(result, {"ok": True, "errors": []})

        result = check_tool_args(
            {"path": "a.txt", "count": 3, "ratio": 0.5, "verbose": True, "tags": ["x"]},
            SCHEMA,
        )
        self.assertEqual(result, {"ok": True, "errors": []})

    # 必須キーが無ければ、そのキーを報告して ok=False になる。
    def test_missing_required_key_is_reported(self):
        result = check_tool_args({"path": "a.txt"}, SCHEMA)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["errors"]), 1)
        self.assertIn("count", result["errors"][0])

    # 定義に無いキーは余計なキーとして拒否される。
    def test_unknown_key_is_rejected(self):
        result = check_tool_args({"path": "a.txt", "count": 1, "extra": 9}, SCHEMA)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["errors"]), 1)
        self.assertIn("extra", result["errors"][0])

    # 値の型が定義と合わなければ、型違いとして報告される。
    def test_type_mismatch_is_reported(self):
        result = check_tool_args({"path": 123, "count": 1}, SCHEMA)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["errors"]), 1)
        self.assertIn("path", result["errors"][0])

    # bool は int として受け付けず、float は int を受け付ける。
    def test_bool_is_not_accepted_as_int_but_int_is_accepted_as_float(self):
        result = check_tool_args({"path": "a", "count": True}, SCHEMA)
        self.assertFalse(result["ok"])
        self.assertIn("count", result["errors"][0])

        result = check_tool_args({"path": "a", "count": 1, "ratio": 2}, SCHEMA)
        self.assertTrue(result["ok"])

        # float の定義に bool を渡した場合も拒否する。
        result = check_tool_args({"path": "a", "count": 1, "ratio": False}, SCHEMA)
        self.assertFalse(result["ok"])

    # schema の型名が既定の5種類にない場合は ValueError になる。
    def test_unknown_type_name_raises(self):
        with self.assertRaises(ValueError):
            check_tool_args({"path": "a"}, {"required": {"path": "dict"}, "optional": {}})
        with self.assertRaises(ValueError):
            check_tool_args({}, {"required": {}, "optional": {"x": "Any"}})

    # args または schema が dict でない場合は ValueError になる。
    def test_non_dict_inputs_raise(self):
        with self.assertRaises(ValueError):
            check_tool_args(["path"], SCHEMA)
        with self.assertRaises(ValueError):
            check_tool_args({}, ["required"])

    # 複数の問題は、すべて errors に入って ok=False になる。
    def test_multiple_problems_are_all_reported(self):
        result = check_tool_args({"count": "x", "zzz": 1}, SCHEMA)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["errors"]), 3)


if __name__ == "__main__":
    unittest.main()
