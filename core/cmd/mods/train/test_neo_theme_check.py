import unittest

from neo_theme_check import check_theme


class CheckThemeTest(unittest.TestCase):
    # 正常系: 許可された 3 つのテーマ名を受け入れることを確認する

    def test_accepts_light_dark_system(self):
        for theme in ("light", "dark", "system"):
            with self.subTest(theme=theme):
                self.assertEqual(check_theme(theme), {"ok": True, "problems": []})

    # 境界値: 大文字違い・前後の空白・空文字を確認する

    def test_uppercase_gets_lowercase_hint(self):
        result = check_theme("Dark")
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["テーマ名は小文字で指定してください（例: dark）"])

    def test_surrounding_space_is_rejected(self):
        self.assertFalse(check_theme(" light")["ok"])

    def test_empty_string_is_rejected_without_exception(self):
        result = check_theme("")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 値エラー: 対応していないテーマ名は問題として返すことを確認する

    def test_unsupported_theme_is_reported(self):
        result = check_theme("blue")
        self.assertFalse(result["ok"])
        self.assertIn('テーマは "light"・"dark"・"system" のいずれかである必要があります', result["problems"])

    def test_similar_word_is_rejected(self):
        self.assertFalse(check_theme("auto")["ok"])

    # 型エラー: str 以外（None・数値・bool）は TypeError にすることを確認する

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            check_theme(None)
        with self.assertRaises(TypeError):
            check_theme(0)
        with self.assertRaises(TypeError):
            check_theme(True)


if __name__ == "__main__":
    unittest.main()
