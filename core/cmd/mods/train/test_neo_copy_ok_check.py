import unittest

from neo_copy_ok_check import neo_copy_ok_check


class NeoCopyOkCheckTest(unittest.TestCase):
    # 正常系: 内容がある文字列は ok になることを確認する

    def test_non_empty_is_ok(self):
        self.assertEqual(neo_copy_ok_check("本文"), {"ok": True, "problems": []})

    def test_whitespace_only_counts_as_content(self):
        self.assertEqual(neo_copy_ok_check(" "), {"ok": True, "problems": []})

    # 拒否系: 空文字列と型違いを確認する

    def test_empty_reports_problem(self):
        self.assertEqual(
            neo_copy_ok_check(""),
            {"ok": False, "problems": ["コピーする内容がない"]},
        )

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_copy_ok_check(None)


if __name__ == "__main__":
    unittest.main()
