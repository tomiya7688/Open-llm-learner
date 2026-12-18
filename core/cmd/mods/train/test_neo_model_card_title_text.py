import unittest

from neo_model_card_title_text import neo_model_card_title_text


class NeoModelCardTitleTextTest(unittest.TestCase):
    # 正常系: 見出しの作成と空白の扱いを確認する

    def test_simple_name_makes_title(self):
        self.assertEqual(neo_model_card_title_text("neo-7b"), "モデルカード: neo-7b")

    def test_leading_and_trailing_spaces_are_removed(self):
        self.assertEqual(neo_model_card_title_text("  neo-7b  "), "モデルカード: neo-7b")

    def test_tabs_and_newlines_are_removed(self):
        self.assertEqual(neo_model_card_title_text("\tneo-7b\n"), "モデルカード: neo-7b")

    def test_inner_spaces_are_kept(self):
        self.assertEqual(neo_model_card_title_text("neo 7b"), "モデルカード: neo 7b")

    def test_japanese_name_is_kept(self):
        self.assertEqual(neo_model_card_title_text("日本語モデル"), "モデルカード: 日本語モデル")

    def test_prefix_is_exact(self):
        self.assertTrue(neo_model_card_title_text("x").startswith("モデルカード: "))

    def test_return_type_is_str(self):
        self.assertIsInstance(neo_model_card_title_text("x"), str)

    def test_name_with_symbols_is_kept(self):
        self.assertEqual(neo_model_card_title_text("a/b_c-1.0"), "モデルカード: a/b_c-1.0")

    # 異常系: 空名と型違いを確認する

    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_model_card_title_text("")

    def test_spaces_only_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_model_card_title_text("   ")

    def test_tab_only_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_model_card_title_text("\t\n")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_card_title_text(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_card_title_text(7)

    def test_bytes_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_card_title_text(b"neo")

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_card_title_text(["neo"])

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_card_title_text(True)


if __name__ == "__main__":
    unittest.main()
