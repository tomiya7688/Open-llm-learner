import unittest

from neo_dataset_lang_label import neo_dataset_lang_label


class NeoDatasetLangLabelTest(unittest.TestCase):
    # 正常系: 3 つの記号がそれぞれの表示名になることを確認する

    def test_known_codes_map_to_labels(self):
        self.assertEqual(neo_dataset_lang_label("ja"), "日本語")
        self.assertEqual(neo_dataset_lang_label("en"), "英語")
        self.assertEqual(neo_dataset_lang_label("mixed"), "混在")

    # 範囲外: 対応表に無い記号は ValueError になることを確認する

    def test_unknown_code_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_dataset_lang_label("fr")
        with self.assertRaises(ValueError):
            neo_dataset_lang_label("")
        with self.assertRaises(ValueError):
            neo_dataset_lang_label("JA")

    # 型違い: str 以外は TypeError になることを確認する

    def test_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_dataset_lang_label(None)
        with self.assertRaises(TypeError):
            neo_dataset_lang_label(1)
        with self.assertRaises(TypeError):
            neo_dataset_lang_label(True)


if __name__ == "__main__":
    unittest.main()
