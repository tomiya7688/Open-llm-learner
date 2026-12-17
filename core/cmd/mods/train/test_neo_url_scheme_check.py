"""neo_url_scheme_check の試験。正常系と拒否系を確かめる。"""

import unittest

from neo_url_scheme_check import check_url_scheme


class TestCheckUrlScheme(unittest.TestCase):
    # 正常系: https の URL は ok になること
    def test_https_is_ok(self):
        self.assertEqual(check_url_scheme("https://example.com/a"), {"ok": True, "problems": []})

    # 正常系: http の URL は ok になること
    def test_http_is_ok(self):
        self.assertEqual(check_url_scheme("http://localhost:8080"), {"ok": True, "problems": []})

    # 正常系: 大文字の HTTPS も ok になること
    def test_uppercase_scheme_is_ok(self):
        self.assertTrue(check_url_scheme("HTTPS://example.com")["ok"])

    # 正常系: 混在した大文字小文字の http も ok になること
    def test_mixed_case_http_is_ok(self):
        self.assertTrue(check_url_scheme("Http://example.com")["ok"])

    # 正常系: パスが長くても先頭だけで判定されること
    def test_long_path_is_ok(self):
        self.assertTrue(check_url_scheme("https://a.b/" + "x" * 100)["ok"])

    # 正常系: 問題のとき problems に定型の文言が入ること
    def test_bad_scheme_message(self):
        self.assertEqual(check_url_scheme("ftp://example.com")["problems"], ["http か https のみ"])

    # 正常系: 空の文字列は ok でないこと（先頭が一致しない）
    def test_empty_string_not_ok(self):
        self.assertFalse(check_url_scheme("")["ok"])

    # 正常系: スキームだけの「https:」は ok でないこと
    def test_scheme_without_slashes_not_ok(self):
        self.assertFalse(check_url_scheme("https:example.com")["ok"])

    # 拒否系: ftp や file は ok が False
    def test_other_schemes_not_ok(self):
        self.assertFalse(check_url_scheme("ftp://example.com")["ok"])
        self.assertFalse(check_url_scheme("file:///tmp/a")["ok"])

    # 拒否系: 先頭に空白があると ok が False
    def test_leading_space_not_ok(self):
        self.assertFalse(check_url_scheme(" https://example.com")["ok"])

    # 拒否系: 文字列の途中に http:// があっても ok が False
    def test_scheme_in_middle_not_ok(self):
        self.assertFalse(check_url_scheme("example.com/https://x")["ok"])

    # 拒否系: bool は TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_url_scheme(True)

    # 拒否系: None は TypeError
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_url_scheme(None)

    # 拒否系: bytes は TypeError
    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_url_scheme(b"https://example.com")

    # 拒否系: int は TypeError
    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_url_scheme(443)

    # 拒否系: list は TypeError
    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_url_scheme(["https://example.com"])


if __name__ == "__main__":
    unittest.main()
