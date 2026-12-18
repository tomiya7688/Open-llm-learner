import unittest

from neo_resume_compat_check import neo_resume_compat_check


class NeoResumeCompatCheckTest(unittest.TestCase):
    # 正常系: 印が一致すれば ok、不一致は問題になる

    def test_same_signature_is_ok(self):
        self.assertEqual(
            neo_resume_compat_check("abc123", "abc123"),
            {"ok": True, "problems": []},
        )

    def test_different_signature_is_problem(self):
        self.assertEqual(
            neo_resume_compat_check("abc123", "abc124"),
            {"ok": False, "problems": ["構造が違うため再開できない"]},
        )

    # 境界: 大文字小文字の違いも別の印として扱う

    def test_case_difference_is_problem(self):
        self.assertFalse(neo_resume_compat_check("ABC", "abc")["ok"])

    def test_empty_strings_match(self):
        self.assertTrue(neo_resume_compat_check("", "")["ok"])

    # 型エラー

    def test_saved_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_resume_compat_check(1, "abc")

    def test_current_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_resume_compat_check("abc", None)


if __name__ == "__main__":
    unittest.main()
