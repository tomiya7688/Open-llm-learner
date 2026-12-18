import unittest

from neo_export_format_label import neo_export_format_label


class NeoExportFormatLabelTest(unittest.TestCase):
    # 正常系: 3 種類の形式がそれぞれの表示名になることを確認する

    def test_known_formats_return_labels(self):
        self.assertEqual(neo_export_format_label("jsonl"), "JSON Lines")
        self.assertEqual(neo_export_format_label("md"), "Markdown")
        self.assertEqual(neo_export_format_label("txt"), "テキスト")

    # 拒否系: 対応のない形式と型違いを確認する

    def test_rejects_unknown_format(self):
        with self.assertRaises(ValueError):
            neo_export_format_label("csv")
        with self.assertRaises(ValueError):
            neo_export_format_label("JSONL")
        with self.assertRaises(ValueError):
            neo_export_format_label("")

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_export_format_label(None)
        with self.assertRaises(TypeError):
            neo_export_format_label(1)


if __name__ == "__main__":
    unittest.main()
