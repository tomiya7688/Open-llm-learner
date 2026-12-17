import unittest

from neo_page_count_text import neo_page_count_text


class NeoPageCountTextTest(unittest.TestCase):
    # 正常系: 割り切れる場合と切り上げの場合を確認する

    def test_exact_division(self):
        self.assertEqual(neo_page_count_text(30, 10), "3 ページ")

    def test_rounds_up_partial_page(self):
        self.assertEqual(neo_page_count_text(31, 10), "4 ページ")

    def test_one_item_is_one_page(self):
        self.assertEqual(neo_page_count_text(1, 10), "1 ページ")

    def test_zero_items_is_one_page(self):
        self.assertEqual(neo_page_count_text(0, 10), "1 ページ")

    def test_per_page_one(self):
        self.assertEqual(neo_page_count_text(5, 1), "5 ページ")

    def test_large_per_page_is_single_page(self):
        self.assertEqual(neo_page_count_text(7, 100), "1 ページ")

    def test_exact_page_boundary(self):
        self.assertEqual(neo_page_count_text(20, 20), "1 ページ")

    def test_one_over_boundary(self):
        self.assertEqual(neo_page_count_text(21, 20), "2 ページ")

    # 異常系: 負の値・範囲外・型違いを確認する

    def test_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_page_count_text(-1, 10)

    def test_zero_per_page_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_page_count_text(10, 0)

    def test_negative_per_page_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_page_count_text(10, -5)

    def test_float_count_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_page_count_text(10.0, 10)

    def test_str_per_page_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_page_count_text(10, "10")

    def test_bool_count_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_page_count_text(True, 10)

    def test_bool_per_page_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_page_count_text(10, False)

    def test_str_count_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_page_count_text("10", 10)

    def test_float_per_page_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_page_count_text(10, 2.0)


if __name__ == "__main__":
    unittest.main()
