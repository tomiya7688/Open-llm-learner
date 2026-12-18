import unittest

from neo_card_section_text import card_section_text


class CardSectionTextTest(unittest.TestCase):
    # 正常系: 章の件数が「章 N」になることを確認する

    def test_one_title(self):
        self.assertEqual(card_section_text(["はじめに"]), "章 1")

    def test_three_titles(self):
        self.assertEqual(card_section_text(["a", "b", "c"]), "章 3")

    def test_ten_titles(self):
        self.assertEqual(card_section_text([str(i) for i in range(10)]), "章 10")

    def test_duplicate_titles_are_counted(self):
        self.assertEqual(card_section_text(["同じ", "同じ"]), "章 2")

    def test_empty_string_title_is_counted(self):
        self.assertEqual(card_section_text([""]), "章 1")

    def test_long_list_is_counted(self):
        self.assertEqual(card_section_text(["x"] * 100), "章 100")

    def test_result_is_str(self):
        self.assertIsInstance(card_section_text(["a"]), str)

    def test_input_list_is_not_changed(self):
        titles = ["a", "b"]
        card_section_text(titles)
        self.assertEqual(titles, ["a", "b"])

    # 異常系: 空の一覧と型違いを確認する

    def test_empty_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            card_section_text([])

    def test_tuple_raises_type_error(self):
        with self.assertRaises(TypeError):
            card_section_text(("a", "b"))

    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            card_section_text("abc")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            card_section_text(None)

    def test_non_str_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            card_section_text(["a", 1])

    def test_none_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            card_section_text([None])

    def test_nested_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            card_section_text([["a"]])

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            card_section_text(3)


if __name__ == "__main__":
    unittest.main()
