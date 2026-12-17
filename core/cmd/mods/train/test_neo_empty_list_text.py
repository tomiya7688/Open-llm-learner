import unittest

from neo_empty_list_text import neo_empty_list_text


class NeoEmptyListTextTest(unittest.TestCase):
    # 正常系: 空と件数の表示を確認する

    def test_zero_shows_empty_message(self):
        self.assertEqual(neo_empty_list_text(0), "表示するものがありません")

    def test_one_shows_count(self):
        self.assertEqual(neo_empty_list_text(1), "1 件")

    def test_many_shows_count(self):
        self.assertEqual(neo_empty_list_text(12), "12 件")

    def test_large_count(self):
        self.assertEqual(neo_empty_list_text(10000), "10000 件")

    def test_count_has_space_before_unit(self):
        self.assertEqual(neo_empty_list_text(3), "3 件")

    def test_returns_str(self):
        self.assertIsInstance(neo_empty_list_text(0), str)

    def test_zero_differs_from_one(self):
        self.assertNotEqual(neo_empty_list_text(0), neo_empty_list_text(1))

    def test_two_shows_count(self):
        self.assertEqual(neo_empty_list_text(2), "2 件")

    # 異常系: 負の値と型違いを確認する

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_empty_list_text(-1)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_empty_list_text(1.0)

    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_empty_list_text("3")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_empty_list_text(None)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_empty_list_text(True)

    def test_very_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_empty_list_text(-100)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_empty_list_text([1])

    def test_bool_false_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_empty_list_text(False)


if __name__ == "__main__":
    unittest.main()
