import unittest

from neo_env_var_name_check import env_var_name_check

OK = {"ok": True, "problems": []}
NG = {"ok": False, "problems": ["環境変数名が不正"]}


class EnvVarNameCheckTest(unittest.TestCase):
    # 正常系: 正しい書式の環境変数名を確認する

    def test_accepts_simple_name(self):
        self.assertEqual(env_var_name_check("HOME"), OK)

    def test_accepts_underscore_name(self):
        self.assertEqual(env_var_name_check("CUDA_VISIBLE_DEVICES"), OK)

    def test_accepts_digits_after_head(self):
        self.assertEqual(env_var_name_check("HF2_TOKEN_PATH"), OK)

    def test_accepts_single_letter(self):
        self.assertEqual(env_var_name_check("A"), OK)

    def test_accepts_leading_underscore_after_letter(self):
        self.assertEqual(env_var_name_check("A_"), OK)

    def test_accepts_long_name(self):
        self.assertEqual(env_var_name_check("NEO_CHECKPOINT_DIR"), OK)

    def test_accepts_digit_inside(self):
        self.assertEqual(env_var_name_check("GPU0"), OK)

    def test_problems_empty_when_ok(self):
        self.assertEqual(env_var_name_check("PATH")["problems"], [])

    # 拒否系: 書式違いと型違いを確認する

    def test_rejects_lowercase(self):
        self.assertEqual(env_var_name_check("path"), NG)

    def test_rejects_leading_digit(self):
        self.assertEqual(env_var_name_check("1ABC"), NG)

    def test_rejects_leading_underscore(self):
        self.assertEqual(env_var_name_check("_ABC"), NG)

    def test_rejects_hyphen(self):
        self.assertEqual(env_var_name_check("MY-VAR"), NG)

    def test_rejects_empty(self):
        self.assertEqual(env_var_name_check(""), NG)

    def test_rejects_trailing_newline(self):
        self.assertEqual(env_var_name_check("HOME\n"), NG)

    def test_rejects_space(self):
        self.assertEqual(env_var_name_check("MY VAR"), NG)

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            env_var_name_check(None)
        with self.assertRaises(TypeError):
            env_var_name_check(b"HOME")


if __name__ == "__main__":
    unittest.main()
