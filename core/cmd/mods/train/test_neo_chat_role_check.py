import inspect
import json
import unittest

from neo_chat_role_check import neo_chat_role_check


class NeoChatRoleCheckTest(unittest.TestCase):
    # 正常系: 許可された 3 つの値は ok になる

    def test_allowed_roles_are_ok(self):
        for role in ("user", "assistant", "system"):
            self.assertEqual(neo_chat_role_check(role), {"ok": True, "problems": []})

    # 範囲外: 許可されない値は problems に理由が入る

    def test_unknown_role_reports_problem(self):
        for role in ("tool", "User", ""):
            result = neo_chat_role_check(role)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    # 型違い: str 以外は TypeError

    def test_non_str_raises_type_error(self):
        for value in (None, 0, True):
            with self.assertRaises(TypeError):
                neo_chat_role_check(value)

    # 仕様コメント: 公開関数の直前の JSON 風コメントが読めること

    def test_json_comment_is_parseable(self):
        module_lines = open(inspect.getsourcefile(neo_chat_role_check), encoding="utf-8").read().splitlines()
        index = next(i for i, line in enumerate(module_lines) if line.startswith("def neo_chat_role_check("))
        data = json.loads(module_lines[index - 1][1:].strip())
        self.assertIn("責務", data)


if __name__ == "__main__":
    unittest.main()
