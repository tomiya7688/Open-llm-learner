import unittest

from neo_ocr_lang_label import neo_ocr_lang_label


class NeoOcrLangLabelTest(unittest.TestCase):
    # 正常系: 三つの言語コードを表示名にする

    def test_maps_supported_codes(self):
        self.assertEqual(neo_ocr_lang_label("ja"), "日本語")
        self.assertEqual(neo_ocr_lang_label("en"), "英語")
        self.assertEqual(neo_ocr_lang_label("mixed"), "混在")

    # 拒否系: 未知の値は ValueError、型違いは TypeError にする

    def test_rejects_unknown_code(self):
        with self.assertRaises(ValueError):
            neo_ocr_lang_label("fr")
        with self.assertRaises(ValueError):
            neo_ocr_lang_label("JA")

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_ocr_lang_label(None)


if __name__ == "__main__":
    unittest.main()
