import unittest

from neo_import_count_text import neo_import_count_text


class NeoImportCountTextTest(unittest.TestCase):
    # 正常系: 件数の表示を確認する

    def test_shows_count(self):
        self.assertEqual(neo_import_count_text(0), "取り込み 0 件")
        self.assertEqual(neo_import_count_text(12), "取り込み 12 件")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_import_count_text(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_import_count_text(True)
        with self.assertRaises(TypeError):
            neo_import_count_text(1.0)


if __name__ == "__main__":
    unittest.main()
