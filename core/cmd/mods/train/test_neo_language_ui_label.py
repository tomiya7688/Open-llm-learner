import unittest

from neo_language_ui_label import neo_language_ui_label


class NeoLanguageUiLabelTest(unittest.TestCase):
    # 正常系: 対応言語の表示名を確認する

    def test_returns_label_for_supported_languages(self):
        self.assertEqual(neo_language_ui_label("ja"), "日本語")
        self.assertEqual(neo_language_ui_label("en"), "English")

    # 拒否系: 未対応の値と型違いを確認する

    def test_rejects_unsupported_language(self):
        for lang in ("fr", "", "JA", " ja"):
            with self.assertRaises(ValueError):
                neo_language_ui_label(lang)

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            neo_language_ui_label(None)
        with self.assertRaises(TypeError):
            neo_language_ui_label(1)


if __name__ == "__main__":
    unittest.main()
