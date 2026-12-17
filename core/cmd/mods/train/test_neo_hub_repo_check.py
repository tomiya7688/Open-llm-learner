import unittest

from neo_hub_repo_check import neo_hub_repo_check


class NeoHubRepoCheckTest(unittest.TestCase):
    # 正常系: 正しい形のリポジトリ名を受け入れることを確認する

    def test_simple_name_is_ok(self):
        self.assertEqual(neo_hub_repo_check("owner/model"), {"ok": True, "problems": []})

    def test_hyphen_and_underscore_are_ok(self):
        self.assertTrue(neo_hub_repo_check("user1/my-model_v2")["ok"])

    def test_dot_in_name_is_ok(self):
        self.assertTrue(neo_hub_repo_check("org/llm.7b")["ok"])

    def test_digits_only_are_ok(self):
        self.assertTrue(neo_hub_repo_check("123/456")["ok"])

    def test_uppercase_is_ok(self):
        self.assertTrue(neo_hub_repo_check("OpenAI/GPT")["ok"])

    def test_single_char_parts_are_ok(self):
        self.assertTrue(neo_hub_repo_check("a/b")["ok"])

    def test_name_starting_with_dot_is_ok(self):
        self.assertTrue(neo_hub_repo_check("a/.hidden")["ok"])

    def test_problems_empty_when_ok(self):
        self.assertEqual(neo_hub_repo_check("a/b")["problems"], [])

    # 拒否系: 形式違いと型違いを確認する

    def test_empty_string_is_not_ok(self):
        self.assertFalse(neo_hub_repo_check("")["ok"])

    def test_no_slash_is_not_ok(self):
        result = neo_hub_repo_check("abc")
        self.assertEqual(result, {"ok": False, "problems": ["リポジトリ名の形式が不正"]})

    def test_two_slashes_is_not_ok(self):
        self.assertFalse(neo_hub_repo_check("a/b/c")["ok"])

    def test_missing_owner_is_not_ok(self):
        self.assertFalse(neo_hub_repo_check("/b")["ok"])

    def test_missing_name_is_not_ok(self):
        self.assertFalse(neo_hub_repo_check("a/")["ok"])

    def test_space_is_not_ok(self):
        self.assertFalse(neo_hub_repo_check("a/b c")["ok"])

    def test_trailing_newline_is_not_ok(self):
        self.assertFalse(neo_hub_repo_check("a/b\n")["ok"])

    def test_non_ascii_is_not_ok(self):
        self.assertFalse(neo_hub_repo_check("日本/c")["ok"])

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_hub_repo_check(None)

    def test_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_hub_repo_check(True)


if __name__ == "__main__":
    unittest.main()
