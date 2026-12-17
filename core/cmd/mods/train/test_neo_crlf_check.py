import unittest

from neo_crlf_check import crlf_check


class CrlfCheckTest(unittest.TestCase):
    # 正常系: CRLF を含まない文字列は ok になることを確認する

    def test_plain_ascii(self):
        self.assertEqual(crlf_check("abc"), {"ok": True, "problems": []})

    def test_empty_string(self):
        self.assertEqual(crlf_check(""), {"ok": True, "problems": []})

    def test_lf_only(self):
        self.assertEqual(crlf_check("a\nb"), {"ok": True, "problems": []})

    def test_cr_only(self):
        self.assertEqual(crlf_check("a\rb"), {"ok": True, "problems": []})

    def test_lf_then_cr_is_not_crlf(self):
        self.assertEqual(crlf_check("a\n\rb"), {"ok": True, "problems": []})

    def test_trailing_cr_is_not_crlf(self):
        self.assertEqual(crlf_check("x\r"), {"ok": True, "problems": []})

    def test_japanese_text(self):
        self.assertEqual(crlf_check("漢字"), {"ok": True, "problems": []})

    def test_single_newline_at_end(self):
        self.assertEqual(crlf_check("\n"), {"ok": True, "problems": []})

    # 異常系: CRLF を含む文字列と型違いを確認する

    def test_crlf_in_middle(self):
        self.assertEqual(crlf_check("a\r\nb"), {"ok": False, "problems": ["CRLF を含む"]})

    def test_crlf_only(self):
        self.assertEqual(crlf_check("\r\n"), {"ok": False, "problems": ["CRLF を含む"]})

    def test_crlf_at_end(self):
        self.assertEqual(crlf_check("line1\r\n"), {"ok": False, "problems": ["CRLF を含む"]})

    def test_repeated_crlf(self):
        self.assertEqual(crlf_check("\r\n\r\n"), {"ok": False, "problems": ["CRLF を含む"]})

    def test_crlf_after_japanese(self):
        self.assertEqual(crlf_check("先頭\r\n"), {"ok": False, "problems": ["CRLF を含む"]})

    def test_several_crlf_lines(self):
        self.assertEqual(crlf_check("a\r\nb\r\nc"), {"ok": False, "problems": ["CRLF を含む"]})

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            crlf_check(None)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            crlf_check(b"a\r\n")


if __name__ == "__main__":
    unittest.main()
