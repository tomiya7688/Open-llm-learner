import unittest

from neo_image_format_label import neo_image_format_label


class NeoImageFormatLabelTest(unittest.TestCase):
    # 正常系: 3 つの形式の表示名を確認する

    def test_maps_each_format_to_label(self):
        self.assertEqual(neo_image_format_label("png"), "PNG")
        self.assertEqual(neo_image_format_label("jpg"), "JPEG")
        self.assertEqual(neo_image_format_label("webp"), "WebP")

    # 範囲境界: 対応表に無い値は ValueError とする

    def test_rejects_unknown_format(self):
        with self.assertRaises(ValueError):
            neo_image_format_label("gif")
        with self.assertRaises(ValueError):
            neo_image_format_label("PNG")

    # 型エラー: str 以外（bool を含む）は TypeError とする

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_image_format_label(None)
        with self.assertRaises(TypeError):
            neo_image_format_label(True)


if __name__ == "__main__":
    unittest.main()
