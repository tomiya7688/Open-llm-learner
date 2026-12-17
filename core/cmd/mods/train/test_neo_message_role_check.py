import unittest

from neo_message_role_check import ALLOWED_ROLES, check_message_role


class CheckMessageRoleTest(unittest.TestCase):
    # 正常系: 3 種類の役割はいずれも ok になることを確認する

    def test_accepts_each_allowed_role(self):
        for role in ("system", "user", "assistant"):
            with self.subTest(role=role):
                self.assertEqual(check_message_role(role), {"ok": True, "problems": []})

    def test_allowed_roles_constant_is_the_three_roles(self):
        self.assertEqual(ALLOWED_ROLES, ("system", "user", "assistant"))

    # 境界値: 大文字・空白・空文字は正規化せず不正として返すことを確認する

    def test_empty_string_is_reported_as_problem(self):
        result = check_message_role("")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_case_and_whitespace_are_not_normalized(self):
        for role in ("User", "ASSISTANT", " user", "user "):
            with self.subTest(role=role):
                self.assertFalse(check_message_role(role)["ok"])

    def test_unknown_role_returns_problem_list(self):
        result = check_message_role("tool")
        self.assertEqual(result["ok"], False)
        self.assertIsInstance(result["problems"], list)
        self.assertIn("system・user・assistant", result["problems"][0])

    # 型エラー: None・数値・bool は TypeError になることを確認する

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_message_role(None)

    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_message_role(1)
        with self.assertRaises(TypeError):
            check_message_role(True)
        with self.assertRaises(TypeError):
            check_message_role(b"user")


if __name__ == "__main__":
    unittest.main()
