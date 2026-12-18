import unittest

from neo_lang_guess_label import neo_lang_guess_label


class NeoLangGuessLabelTest(unittest.TestCase):
    # 正常系: 対応する言語コードのラベルを確認する

    def test_maps_supported_codes(self):
        self.assertEqual(neo_lang_guess_label("ja"), "日本語")
        self.assertEqual(neo_lang_guess_label("en"), "英語")
        self.assertEqual(neo_lang_guess_label("code"), "コード")

    # 拒否系: 対応外の値と型違いを確認する

    def test_rejects_unknown_code(self):
        with self.assertRaises(ValueError):
            neo_lang_guess_label("fr")
        with self.assertRaises(ValueError):
            neo_lang_guess_label("")
        with self.assertRaises(ValueError):
            neo_lang_guess_label("JA")

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            neo_lang_guess_label(None)
        with self.assertRaises(TypeError):
            neo_lang_guess_label(1)


if __name__ == "__main__":
    unittest.main()
