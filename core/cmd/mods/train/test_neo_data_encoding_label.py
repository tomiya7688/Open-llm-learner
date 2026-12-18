import unittest

from neo_data_encoding_label import neo_data_encoding_label


class NeoDataEncodingLabelTest(unittest.TestCase):
    # 正常系: 4 種の文字コードを表示名にする
    def test_labels(self):
        self.assertEqual(neo_data_encoding_label("utf-8"), "UTF-8")
        self.assertEqual(neo_data_encoding_label("utf-16"), "UTF-16")
        self.assertEqual(neo_data_encoding_label("shift_jis"), "Shift_JIS")
        self.assertEqual(neo_data_encoding_label("euc_jp"), "EUC-JP")

    # 範囲外: 対応表に無い文字コードは ValueError（大文字は対応外）
    def test_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_encoding_label("latin-1")
        with self.assertRaises(ValueError):
            neo_data_encoding_label("")
        with self.assertRaises(ValueError):
            neo_data_encoding_label("UTF-8")

    # 型エラー: str 以外は TypeError（bool を含む）
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_encoding_label(None)
        with self.assertRaises(TypeError):
            neo_data_encoding_label(True)
        with self.assertRaises(TypeError):
            neo_data_encoding_label(8)


if __name__ == "__main__":
    unittest.main()
