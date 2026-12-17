import unittest

from neo_cli_flag_name_check import cli_flag_name_check

OK = {"ok": True, "problems": []}
NG = {"ok": False, "problems": ["フラグ名が不正"]}


class CliFlagNameCheckTest(unittest.TestCase):
    # 正常系: 正しい書式のフラグ名を確認する

    def test_accepts_simple_name(self):
        self.assertEqual(cli_flag_name_check("--epochs"), OK)

    def test_accepts_hyphenated_name(self):
        self.assertEqual(cli_flag_name_check("--batch-size"), OK)

    def test_accepts_name_with_digits(self):
        self.assertEqual(cli_flag_name_check("--fp16"), OK)

    def test_accepts_single_letter(self):
        self.assertEqual(cli_flag_name_check("--x"), OK)

    def test_accepts_digit_only_name(self):
        self.assertEqual(cli_flag_name_check("--2"), OK)

    def test_accepts_multiple_hyphens(self):
        self.assertEqual(cli_flag_name_check("--max-grad-norm"), OK)

    def test_accepts_trailing_hyphen(self):
        self.assertEqual(cli_flag_name_check("--a-"), OK)

    def test_problems_empty_when_ok(self):
        self.assertEqual(cli_flag_name_check("--seed")["problems"], [])

    # 拒否系: 書式違いと型違いを確認する

    def test_rejects_single_hyphen(self):
        self.assertEqual(cli_flag_name_check("-e"), NG)

    def test_rejects_uppercase(self):
        self.assertEqual(cli_flag_name_check("--Epochs"), NG)

    def test_rejects_underscore(self):
        self.assertEqual(cli_flag_name_check("--batch_size"), NG)

    def test_rejects_missing_prefix(self):
        self.assertEqual(cli_flag_name_check("epochs"), NG)

    def test_rejects_double_hyphen_only(self):
        self.assertEqual(cli_flag_name_check("--"), NG)

    def test_rejects_trailing_newline(self):
        self.assertEqual(cli_flag_name_check("--epochs\n"), NG)

    def test_rejects_space(self):
        self.assertEqual(cli_flag_name_check("--batch size"), NG)

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            cli_flag_name_check(None)
        with self.assertRaises(TypeError):
            cli_flag_name_check(1)


if __name__ == "__main__":
    unittest.main()
