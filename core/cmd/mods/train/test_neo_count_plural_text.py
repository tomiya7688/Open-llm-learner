import unittest

from neo_count_plural_text import neo_count_plural_text


class NeoCountPluralTextTest(unittest.TestCase):
    # 正常系: 単位が「件」の場合と、それ以外の場合を確認する

    def test_unit_ken_is_not_repeated(self):
        self.assertEqual(neo_count_plural_text(3, "件"), "3 件")

    def test_other_unit_is_appended(self):
        self.assertEqual(neo_count_plural_text(3, "画像"), "3 件の画像")
        self.assertEqual(neo_count_plural_text(0, "項目"), "0 件の項目")

    # 拒否系: 負の件数、空の単位、型違いを確認する

    def test_rejects_negative_count(self):
        with self.assertRaises(ValueError):
            neo_count_plural_text(-1, "件")

    def test_rejects_empty_or_blank_unit(self):
        with self.assertRaises(ValueError):
            neo_count_plural_text(1, "")
        with self.assertRaises(ValueError):
            neo_count_plural_text(1, "  ")

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_count_plural_text(True, "件")
        with self.assertRaises(TypeError):
            neo_count_plural_text(1, None)
