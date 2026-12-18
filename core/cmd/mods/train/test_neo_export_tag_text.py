import unittest

from neo_export_tag_text import neo_export_tag_text


class NeoExportTagTextTest(unittest.TestCase):
    # 正常系: 空でない印の前に「:」が付くことを確認する

    def test_prefixes_colon(self):
        self.assertEqual(neo_export_tag_text("latest"), ":latest")
        self.assertEqual(neo_export_tag_text("v1.2"), ":v1.2")

    # 範囲境界: 1 字の印は受け付け、空文字は ValueError になることを確認する

    def test_single_char_is_accepted(self):
        self.assertEqual(neo_export_tag_text("1"), ":1")

    def test_rejects_empty_with_value_error(self):
        with self.assertRaises(ValueError):
            neo_export_tag_text("")

    # 型エラー: str 以外（bool を含む）は TypeError になることを確認する

    def test_rejects_non_str_with_type_error(self):
        with self.assertRaises(TypeError):
            neo_export_tag_text(None)
        with self.assertRaises(TypeError):
            neo_export_tag_text(False)
        with self.assertRaises(TypeError):
            neo_export_tag_text(3)


if __name__ == "__main__":
    unittest.main()
