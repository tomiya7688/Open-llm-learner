import unittest

from neo_ocr_lang_label_u9005 import neo_ocr_lang_label_u9005


class NeoOcrLangLabelTest(unittest.TestCase):
    # 正常系: 3 つの言語の表示名を確認する

    def test_maps_each_lang_to_label(self):
        self.assertEqual(neo_ocr_lang_label_u9005("ja"), "日本語")
        self.assertEqual(neo_ocr_lang_label_u9005("en"), "英語")
        self.assertEqual(neo_ocr_lang_label_u9005("mixed"), "混在")

    # 範囲境界: 対応表に無い値は ValueError とする

    def test_rejects_unknown_lang(self):
        with self.assertRaises(ValueError):
            neo_ocr_lang_label_u9005("fr")
        with self.assertRaises(ValueError):
            neo_ocr_lang_label_u9005("JA")

    # 型エラー: str 以外（bool を含む）は TypeError とする

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_ocr_lang_label_u9005(None)
        with self.assertRaises(TypeError):
            neo_ocr_lang_label_u9005(False)


if __name__ == "__main__":
    unittest.main()
