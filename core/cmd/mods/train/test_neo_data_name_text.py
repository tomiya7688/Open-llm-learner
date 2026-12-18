import unittest

from neo_data_name_text import neo_data_name_text


class NeoDataNameTextTest(unittest.TestCase):
    # 正常系: 前後の空白を取り「データ: 名前」にする

    def test_simple_name(self):
        self.assertEqual(neo_data_name_text("corpus"), "データ: corpus")

    def test_surrounding_spaces_are_removed(self):
        self.assertEqual(neo_data_name_text("  corpus \t"), "データ: corpus")

    def test_inner_space_is_kept(self):
        self.assertEqual(neo_data_name_text(" news data "), "データ: news data")

    def test_japanese_name(self):
        self.assertEqual(neo_data_name_text("記事"), "データ: 記事")

    # 異常系: 空白だけは ValueError、型違いは TypeError

    def test_empty_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_name_text("")

    def test_spaces_only_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_name_text("  \t ")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_name_text(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_name_text(1)


if __name__ == "__main__":
    unittest.main()
