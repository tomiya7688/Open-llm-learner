import unittest

from neo_text_fit_check import text_fit_check


class TextFitCheckTest(unittest.TestCase):
    # 正常系: 上限以下なら収まり、超えれば超過になることを確認する

    def test_shorter_than_width_is_ok(self):
        self.assertEqual(text_fit_check("abc", 10), {"ok": True, "problems": []})

    def test_equal_to_width_is_ok(self):
        self.assertEqual(text_fit_check("abc", 3), {"ok": True, "problems": []})

    def test_one_over_width_is_not_ok(self):
        self.assertEqual(text_fit_check("abcd", 3), {"ok": False, "problems": ["幅を超過"]})

    def test_empty_string_fits_width_one(self):
        self.assertEqual(text_fit_check("", 1), {"ok": True, "problems": []})

    def test_single_char_fits_width_one(self):
        self.assertEqual(text_fit_check("あ", 1), {"ok": True, "problems": []})

    def test_two_chars_exceed_width_one(self):
        self.assertEqual(text_fit_check("ab", 1), {"ok": False, "problems": ["幅を超過"]})

    def test_long_text_within_limit(self):
        self.assertEqual(text_fit_check("a" * 100, 100), {"ok": True, "problems": []})

    def test_long_text_over_limit(self):
        self.assertEqual(text_fit_check("a" * 101, 100), {"ok": False, "problems": ["幅を超過"]})

    # 異常系: 型違いと幅の範囲外を確認する

    def test_none_text_raises_type_error(self):
        with self.assertRaises(TypeError):
            text_fit_check(None, 3)

    def test_int_text_raises_type_error(self):
        with self.assertRaises(TypeError):
            text_fit_check(123, 3)

    def test_zero_width_raises_value_error(self):
        with self.assertRaises(ValueError):
            text_fit_check("abc", 0)

    def test_negative_width_raises_value_error(self):
        with self.assertRaises(ValueError):
            text_fit_check("abc", -1)

    def test_str_width_raises_type_error(self):
        with self.assertRaises(TypeError):
            text_fit_check("abc", "3")

    def test_float_width_raises_type_error(self):
        with self.assertRaises(TypeError):
            text_fit_check("abc", 1.5)

    def test_bool_width_raises_type_error(self):
        with self.assertRaises(TypeError):
            text_fit_check("abc", True)

    def test_none_width_raises_type_error(self):
        with self.assertRaises(TypeError):
            text_fit_check("abc", None)


if __name__ == "__main__":
    unittest.main()
