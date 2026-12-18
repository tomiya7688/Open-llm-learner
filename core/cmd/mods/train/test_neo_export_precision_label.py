import unittest

from neo_export_precision_label import neo_export_precision_label


class NeoExportPrecisionLabelTest(unittest.TestCase):
    # 正常系: 3 種類の記号を日本語の表示にする

    def test_maps_each_precision_to_label(self):
        self.assertEqual(neo_export_precision_label("q8"), "8 ビット量子化")
        self.assertEqual(neo_export_precision_label("q4"), "4 ビット量子化")
        self.assertEqual(neo_export_precision_label("f16"), "16 ビット浮動小数")

    # 拒否系: 表に無い記号と型違いを確認する

    def test_rejects_unknown_precision(self):
        with self.assertRaises(ValueError):
            neo_export_precision_label("f32")
        with self.assertRaises(ValueError):
            neo_export_precision_label("Q8")
        with self.assertRaises(ValueError):
            neo_export_precision_label("")

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_export_precision_label(8)
        with self.assertRaises(TypeError):
            neo_export_precision_label(None)


if __name__ == "__main__":
    unittest.main()
