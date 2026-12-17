import unittest

from neo_newline_count_text import newline_count_text


class NewlineCountTextTest(unittest.TestCase):
    # 正常系: 件数ごとの表示を確認する

    def test_three_lines(self):
        self.assertEqual(newline_count_text(3), "3行の改行")

    def test_zero_means_no_newline(self):
        self.assertEqual(newline_count_text(0), "改行なし")

    def test_one_line(self):
        self.assertEqual(newline_count_text(1), "1行の改行")

    def test_two_lines(self):
        self.assertEqual(newline_count_text(2), "2行の改行")

    def test_ten_lines(self):
        self.assertEqual(newline_count_text(10), "10行の改行")

    def test_large_count(self):
        self.assertEqual(newline_count_text(1000), "1000行の改行")

    def test_returns_str(self):
        self.assertIsInstance(newline_count_text(5), str)

    def test_small_values_in_order(self):
        expected = ["改行なし", "1行の改行", "2行の改行", "3行の改行"]
        for count, text in enumerate(expected):
            with self.subTest(count=count):
                self.assertEqual(newline_count_text(count), text)

    # 拒否系: 負の値と型違いを確認する

    def test_negative_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            newline_count_text(-1)

    def test_large_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            newline_count_text(-100)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            newline_count_text(3.0)

    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            newline_count_text("3")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            newline_count_text(None)

    def test_true_raises_type_error(self):
        with self.assertRaises(TypeError):
            newline_count_text(True)

    def test_false_raises_type_error(self):
        with self.assertRaises(TypeError):
            newline_count_text(False)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            newline_count_text([3])


if __name__ == "__main__":
    unittest.main()
