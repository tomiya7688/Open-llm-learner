import unittest

from neo_data_format_label import neo_data_format_label


class NeoDataFormatLabelTest(unittest.TestCase):
    # 正常系: 4 種の記号を表示名にする
    def test_labels(self):
        self.assertEqual(neo_data_format_label("jsonl"), "JSON Lines")
        self.assertEqual(neo_data_format_label("csv"), "CSV")
        self.assertEqual(neo_data_format_label("txt"), "テキスト")
        self.assertEqual(neo_data_format_label("md"), "Markdown")

    # 境界: 対応表に無い近い文字列（大文字・空・前後の空白）は ValueError
    def test_boundary_unknown(self):
        for bad in ["", "JSONL", "csv ", " md", "json"]:
            with self.assertRaises(ValueError):
                neo_data_format_label(bad)

    # 型エラー: None・bytes・整数は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_format_label(None)
        with self.assertRaises(TypeError):
            neo_data_format_label(b"csv")
        with self.assertRaises(TypeError):
            neo_data_format_label(1)


if __name__ == "__main__":
    unittest.main()
