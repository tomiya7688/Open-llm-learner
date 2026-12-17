import unittest

from neo_file_count_text import file_count_text


class FileCountTextTest(unittest.TestCase):
    # 正常系: 通常の件数と 3 桁区切りを確認する

    def test_small_count_is_shown_as_is(self):
        self.assertEqual(file_count_text(12), "12 ファイル")

    def test_thousands_get_comma_separator(self):
        self.assertEqual(file_count_text(1234), "1,234 ファイル")

    def test_million_gets_two_separators(self):
        self.assertEqual(file_count_text(1234567), "1,234,567 ファイル")

    # 境界値: 0 と区切りの切れ目を確認する

    def test_zero_is_shown(self):
        self.assertEqual(file_count_text(0), "0 ファイル")

    def test_boundary_999_and_1000(self):
        # 3 桁区切りが入る直前と直後の境界を確認する
        self.assertEqual(file_count_text(999), "999 ファイル")
        self.assertEqual(file_count_text(1000), "1,000 ファイル")

    # 値エラー: 負の値は ValueError になることを確認する

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            file_count_text(-1)

    def test_negative_boundary_raises_but_zero_passes(self):
        with self.assertRaises(ValueError):
            file_count_text(-1)
        self.assertEqual(file_count_text(0), "0 ファイル")

    # 型エラー: float・str・bool は TypeError になることを確認する

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            file_count_text(1.0)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            file_count_text(True)

    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            file_count_text("12")


if __name__ == "__main__":
    unittest.main()
