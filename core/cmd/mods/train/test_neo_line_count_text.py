import unittest

from neo_line_count_text import line_count_text


class LineCountTextTest(unittest.TestCase):
    # 正常系: 通常の行数が「N 行」の形になることを確認する

    def test_formats_typical_count(self):
        self.assertEqual(line_count_text(12), "12 行")

    def test_formats_large_count(self):
        self.assertEqual(line_count_text(123456), "123456 行")

    # 境界値: 0 と 1 の表示を確認する

    def test_zero_is_shown_explicitly(self):
        self.assertEqual(line_count_text(0), "0 行")

    def test_one_line(self):
        self.assertEqual(line_count_text(1), "1 行")

    # 拒否系: 型違いと範囲外を確認する

    def test_rejects_bool_even_though_it_is_int(self):
        with self.assertRaises(TypeError):
            line_count_text(True)
        with self.assertRaises(TypeError):
            line_count_text(False)

    def test_rejects_float_and_str(self):
        with self.assertRaises(TypeError):
            line_count_text(3.0)
        with self.assertRaises(TypeError):
            line_count_text("3")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            line_count_text(None)

    def test_rejects_negative_count(self):
        with self.assertRaises(ValueError):
            line_count_text(-1)


if __name__ == "__main__":
    unittest.main()
