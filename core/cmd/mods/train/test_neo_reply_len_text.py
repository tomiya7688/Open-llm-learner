import unittest

from neo_reply_len_text import reply_len_text


class ReplyLenTextTest(unittest.TestCase):
    # 正常系: 3 桁区切りと境界値を確認する

    def test_zero(self):
        self.assertEqual(reply_len_text(0), "応答 0 字")

    def test_one(self):
        self.assertEqual(reply_len_text(1), "応答 1 字")

    def test_three_digits_no_separator(self):
        self.assertEqual(reply_len_text(999), "応答 999 字")

    def test_first_separator(self):
        self.assertEqual(reply_len_text(1000), "応答 1,000 字")

    def test_sample_value(self):
        self.assertEqual(reply_len_text(1234), "応答 1,234 字")

    def test_millions(self):
        self.assertEqual(reply_len_text(1234567), "応答 1,234,567 字")

    def test_hundred(self):
        self.assertEqual(reply_len_text(100), "応答 100 字")

    def test_large_value(self):
        self.assertEqual(reply_len_text(10 ** 9), "応答 1,000,000,000 字")

    # 異常系: 負と型違いを確認する

    def test_negative_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            reply_len_text(-1)

    def test_large_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            reply_len_text(-1000)

    def test_true_raises_type_error(self):
        with self.assertRaises(TypeError):
            reply_len_text(True)

    def test_false_raises_type_error(self):
        with self.assertRaises(TypeError):
            reply_len_text(False)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            reply_len_text(1.0)

    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            reply_len_text("10")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            reply_len_text(None)

    def test_fraction_raises_type_error(self):
        with self.assertRaises(TypeError):
            reply_len_text(1.5)


if __name__ == "__main__":
    unittest.main()
