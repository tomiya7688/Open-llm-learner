import unittest

from neo_cmd_safety_check import neo_cmd_safety_check


class NeoCmdSafetyCheckTest(unittest.TestCase):
    # 正常系: 危険な記号を含まないコマンドを確認する

    def test_accepts_ls(self):
        self.assertEqual(neo_cmd_safety_check("ls -la"), {"ok": True, "problems": []})

    def test_accepts_empty_string(self):
        self.assertTrue(neo_cmd_safety_check("")["ok"])

    def test_accepts_echo_with_words(self):
        self.assertTrue(neo_cmd_safety_check("echo hello world")["ok"])

    def test_accepts_python_with_options(self):
        self.assertTrue(neo_cmd_safety_check("python3 train.py --epochs 3")["ok"])

    def test_accepts_git_status(self):
        self.assertTrue(neo_cmd_safety_check("git status")["ok"])

    def test_accepts_cat_file(self):
        self.assertTrue(neo_cmd_safety_check("cat a.txt")["ok"])

    def test_accepts_single_ampersand(self):
        self.assertTrue(neo_cmd_safety_check("echo 'a&b'")["ok"])

    def test_accepts_grep_with_pattern(self):
        self.assertTrue(neo_cmd_safety_check("grep -n pattern file.txt")["ok"])

    # 異常系: 危険な記号と型違いを確認する

    def test_rejects_semicolon(self):
        result = neo_cmd_safety_check("ls; rm -rf x")
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["危険な記号"])

    def test_rejects_double_ampersand(self):
        self.assertFalse(neo_cmd_safety_check("a && b")["ok"])

    def test_rejects_pipe(self):
        self.assertFalse(neo_cmd_safety_check("a | b")["ok"])

    def test_rejects_backtick(self):
        self.assertFalse(neo_cmd_safety_check("echo `id`")["ok"])

    def test_rejects_double_pipe(self):
        self.assertFalse(neo_cmd_safety_check("a||b")["ok"])

    def test_rejects_trailing_semicolon(self):
        self.assertFalse(neo_cmd_safety_check("cat x;")["ok"])

    def test_rejects_trailing_double_ampersand(self):
        self.assertFalse(neo_cmd_safety_check("a &&")["ok"])

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_cmd_safety_check(None)

    def test_rejects_bytes(self):
        with self.assertRaises(TypeError):
            neo_cmd_safety_check(b"ls")


if __name__ == "__main__":
    unittest.main()
