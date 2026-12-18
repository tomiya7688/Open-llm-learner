import unittest

from neo_cli_flag_check import neo_cli_flag_check


class NeoCliFlagCheckTest(unittest.TestCase):
    # 正常系: 形式に合う引数名を確認する

    def test_simple_flag(self):
        self.assertTrue(neo_cli_flag_check("--help"))

    def test_flag_with_hyphen(self):
        self.assertTrue(neo_cli_flag_check("--dry-run"))

    def test_flag_with_digit(self):
        self.assertTrue(neo_cli_flag_check("--v2"))

    def test_single_letter_flag(self):
        self.assertTrue(neo_cli_flag_check("--a"))

    def test_multiple_hyphens(self):
        self.assertTrue(neo_cli_flag_check("--max-batch-size"))

    def test_digit_after_hyphen(self):
        self.assertTrue(neo_cli_flag_check("--gpu-2"))

    def test_long_name(self):
        self.assertTrue(neo_cli_flag_check("--" + "a" * 50))

    def test_empty_string_is_false_not_error(self):
        self.assertFalse(neo_cli_flag_check(""))

    # 異常系: 形式外の引数名と型違いを確認する

    def test_rejects_single_dash(self):
        self.assertFalse(neo_cli_flag_check("-h"))

    def test_rejects_uppercase(self):
        self.assertFalse(neo_cli_flag_check("--Help"))

    def test_rejects_leading_digit(self):
        self.assertFalse(neo_cli_flag_check("--1abc"))

    def test_rejects_leading_hyphen_after_prefix(self):
        self.assertFalse(neo_cli_flag_check("---x"))

    def test_rejects_trailing_newline(self):
        self.assertFalse(neo_cli_flag_check("--help\n"))

    def test_rejects_underscore(self):
        self.assertFalse(neo_cli_flag_check("--dry_run"))

    def test_rejects_only_prefix(self):
        self.assertFalse(neo_cli_flag_check("--"))

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_cli_flag_check(None)

    def test_rejects_bytes(self):
        with self.assertRaises(TypeError):
            neo_cli_flag_check(b"--help")


if __name__ == "__main__":
    unittest.main()
