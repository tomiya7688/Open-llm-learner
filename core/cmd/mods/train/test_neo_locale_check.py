import unittest

from neo_locale_check import check_locale


class CheckLocaleTest(unittest.TestCase):
    # 正常系: 許可された 2 つの言語コードを受け入れることを確認する

    def test_accepts_ja(self):
        self.assertEqual(check_locale("ja"), {"ok": True, "problems": []})

    def test_accepts_en(self):
        self.assertEqual(check_locale("en"), {"ok": True, "problems": []})

    # 境界値: 大文字違い・前後の空白・空文字を確認する

    def test_uppercase_gets_lowercase_hint(self):
        result = check_locale("JA")
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["言語コードは小文字で指定してください（例: ja）"])

    def test_surrounding_space_is_rejected(self):
        self.assertFalse(check_locale(" en")["ok"])
        self.assertFalse(check_locale("en ")["ok"])

    def test_empty_string_is_rejected_without_exception(self):
        result = check_locale("")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 値エラー: 対応していない言語コードは問題として返すことを確認する

    def test_unsupported_locale_is_reported(self):
        result = check_locale("fr")
        self.assertFalse(result["ok"])
        self.assertIn('言語コードは "ja" か "en" である必要があります', result["problems"])

    def test_similar_region_code_is_rejected(self):
        self.assertFalse(check_locale("en-US")["ok"])

    # 型エラー: str 以外（None・数値・bool）は TypeError にすることを確認する

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            check_locale(None)
        with self.assertRaises(TypeError):
            check_locale(1)
        with self.assertRaises(TypeError):
            check_locale(False)


if __name__ == "__main__":
    unittest.main()
