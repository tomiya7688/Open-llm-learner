import unittest

from neo_encoding_label_text import neo_encoding_label_text


class NeoEncodingLabelTextTest(unittest.TestCase):
    # 正常系: 3 種の文字コードのラベルを確認する

    def test_known_encodings(self):
        self.assertEqual(neo_encoding_label_text("utf-8"), "UTF-8")
        self.assertEqual(neo_encoding_label_text("shift_jis"), "Shift_JIS")
        self.assertEqual(neo_encoding_label_text("euc-jp"), "EUC-JP")

    def test_case_insensitive(self):
        self.assertEqual(neo_encoding_label_text("UTF-8"), "UTF-8")

    # 拒否系: 対応外と型違いを確認する

    def test_rejects_unknown_encoding(self):
        with self.assertRaises(ValueError):
            neo_encoding_label_text("latin-1")

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_encoding_label_text(None)


if __name__ == "__main__":
    unittest.main()
