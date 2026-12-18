import unittest

from neo_dup_line_count_text import neo_dup_line_count_text


class NeoDupLineCountTextTest(unittest.TestCase):
    # 正常系: 重複行数（総行数 - 一意行数）の表示を確認する

    def test_shows_difference_as_duplicate_count(self):
        self.assertEqual(neo_dup_line_count_text(10, 7), "重複 3 行")

    def test_zero_duplicates_when_all_unique(self):
        self.assertEqual(neo_dup_line_count_text(5, 5), "重複 0 行")

    def test_zero_lines(self):
        self.assertEqual(neo_dup_line_count_text(0, 0), "重複 0 行")

    # 拒否系: 一意が総数を超える・負の値と型違いを確認する

    def test_rejects_unique_greater_than_total(self):
        with self.assertRaises(ValueError):
            neo_dup_line_count_text(3, 4)

    def test_rejects_negative_values(self):
        with self.assertRaises(ValueError):
            neo_dup_line_count_text(-1, 0)
        with self.assertRaises(ValueError):
            neo_dup_line_count_text(3, -1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_dup_line_count_text(True, 0)
        with self.assertRaises(TypeError):
            neo_dup_line_count_text(3, 2.0)


if __name__ == "__main__":
    unittest.main()
