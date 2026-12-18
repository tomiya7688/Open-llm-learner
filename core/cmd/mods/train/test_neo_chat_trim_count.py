import unittest

from neo_chat_trim_count import chat_trim_count


class TestChatTrimCount(unittest.TestCase):
    # 正常系: 超過分の件数を返す
    def test_over_limit(self):
        self.assertEqual(chat_trim_count(10, 4), 6)

    def test_equal_limit_is_zero(self):
        self.assertEqual(chat_trim_count(5, 5), 0)

    def test_under_limit_is_zero(self):
        self.assertEqual(chat_trim_count(3, 5), 0)

    def test_zero_count_is_zero(self):
        self.assertEqual(chat_trim_count(0, 1), 0)

    def test_one_over(self):
        self.assertEqual(chat_trim_count(6, 5), 1)

    def test_limit_one(self):
        self.assertEqual(chat_trim_count(4, 1), 3)

    def test_large_values(self):
        self.assertEqual(chat_trim_count(1000000, 999999), 1)

    def test_result_is_int(self):
        self.assertIsInstance(chat_trim_count(10, 4), int)

    # 異常系: 型違い・範囲外
    def test_count_float_is_type_error(self):
        with self.assertRaises(TypeError):
            chat_trim_count(3.0, 2)

    def test_limit_float_is_type_error(self):
        with self.assertRaises(TypeError):
            chat_trim_count(3, 2.0)

    def test_count_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            chat_trim_count(True, 1)

    def test_limit_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            chat_trim_count(3, False)

    def test_count_str_is_type_error(self):
        with self.assertRaises(TypeError):
            chat_trim_count("3", 1)

    def test_negative_count_is_value_error(self):
        with self.assertRaises(ValueError):
            chat_trim_count(-1, 1)

    def test_zero_limit_is_value_error(self):
        with self.assertRaises(ValueError):
            chat_trim_count(3, 0)

    def test_negative_limit_is_value_error(self):
        with self.assertRaises(ValueError):
            chat_trim_count(3, -2)


if __name__ == "__main__":
    unittest.main()
