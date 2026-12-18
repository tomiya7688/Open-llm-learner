import unittest

from neo_dataset_format_label import neo_dataset_format_label


class NeoDatasetFormatLabelTest(unittest.TestCase):
    # 正常系: 4 形式がそれぞれの表示名になることを確認する

    def test_known_formats_map_to_labels(self):
        self.assertEqual(neo_dataset_format_label("jsonl"), "JSON Lines")
        self.assertEqual(neo_dataset_format_label("txt"), "テキスト")
        self.assertEqual(neo_dataset_format_label("csv"), "CSV")
        self.assertEqual(neo_dataset_format_label("md"), "Markdown")

    # 範囲外: 対応表に無い形式は ValueError になることを確認する

    def test_unknown_format_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_dataset_format_label("parquet")
        with self.assertRaises(ValueError):
            neo_dataset_format_label("")
        with self.assertRaises(ValueError):
            neo_dataset_format_label("CSV")

    # 型違い: str 以外は TypeError になることを確認する

    def test_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_dataset_format_label(None)
        with self.assertRaises(TypeError):
            neo_dataset_format_label(3)
        with self.assertRaises(TypeError):
            neo_dataset_format_label(True)


if __name__ == "__main__":
    unittest.main()
