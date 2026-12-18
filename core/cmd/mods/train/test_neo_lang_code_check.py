import unittest

from neo_lang_code_check import lang_code_check


class LangCodeCheckTest(unittest.TestCase):
    # 正常系: 対応する言語コードを ok にする

    def test_accepts_ja(self):
        self.assertTrue(lang_code_check("ja")["ok"])

    def test_accepts_en(self):
        self.assertTrue(lang_code_check("en")["ok"])

    def test_accepts_zh(self):
        self.assertTrue(lang_code_check("zh")["ok"])

    def test_accepts_ko(self):
        self.assertTrue(lang_code_check("ko")["ok"])

    def test_accepts_other(self):
        self.assertTrue(lang_code_check("other")["ok"])

    def test_ok_result_has_empty_problems(self):
        self.assertEqual(lang_code_check("ja"), {"ok": True, "problems": []})

    def test_result_is_dict_with_ok_and_problems(self):
        result = lang_code_check("en")
        self.assertEqual(set(result.keys()), {"ok", "problems"})

    def test_all_supported_codes_pass(self):
        for code in ("ja", "en", "zh", "ko", "other"):
            with self.subTest(code=code):
                self.assertTrue(lang_code_check(code)["ok"])

    # 異常系: 未対応の言語は problems に入れ、型違いは TypeError

    def test_rejects_french(self):
        self.assertEqual(lang_code_check("fr"), {"ok": False, "problems": ["未対応の言語"]})

    def test_rejects_uppercase(self):
        self.assertFalse(lang_code_check("JA")["ok"])

    def test_rejects_empty_string(self):
        self.assertFalse(lang_code_check("")["ok"])

    def test_rejects_surrounding_space(self):
        self.assertFalse(lang_code_check(" ja")["ok"])

    def test_rejects_region_code(self):
        self.assertFalse(lang_code_check("ja-JP")["ok"])

    def test_rejects_none_with_type_error(self):
        with self.assertRaises(TypeError):
            lang_code_check(None)

    def test_rejects_bytes_with_type_error(self):
        with self.assertRaises(TypeError):
            lang_code_check(b"ja")

    def test_rejects_int_with_type_error(self):
        with self.assertRaises(TypeError):
            lang_code_check(1)


if __name__ == "__main__":
    unittest.main()
