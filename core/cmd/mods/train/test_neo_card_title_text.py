import unittest

from neo_card_title_text import card_title_text


class CardTitleTextTest(unittest.TestCase):
    # 正常系: 名前の表示を確認する

    def test_ascii_model_name(self):
        self.assertEqual(card_title_text("gpt-small"), "モデルカード: gpt-small")

    def test_single_letter_name(self):
        self.assertEqual(card_title_text("A"), "モデルカード: A")

    def test_name_with_space(self):
        self.assertEqual(card_title_text("model v2"), "モデルカード: model v2")

    def test_japanese_name(self):
        self.assertEqual(card_title_text("日本語モデル"), "モデルカード: 日本語モデル")

    def test_name_with_dot_and_underscore(self):
        self.assertEqual(card_title_text("a-b_c.d"), "モデルカード: a-b_c.d")

    def test_long_name(self):
        name = "x" * 64
        self.assertEqual(card_title_text(name), "モデルカード: " + name)

    def test_name_with_digits(self):
        self.assertEqual(card_title_text("tiny123"), "モデルカード: tiny123")

    def test_name_with_leading_space_is_kept(self):
        self.assertEqual(card_title_text(" x"), "モデルカード:  x")

    # 拒否系: 空の名前と型違いを確認する

    def test_rejects_empty_string(self):
        with self.assertRaises(ValueError):
            card_title_text("")

    def test_rejects_spaces_only(self):
        with self.assertRaises(ValueError):
            card_title_text("   ")

    def test_rejects_tab_only(self):
        with self.assertRaises(ValueError):
            card_title_text("\t")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            card_title_text(None)

    def test_rejects_int(self):
        with self.assertRaises(TypeError):
            card_title_text(1)

    def test_rejects_bytes(self):
        with self.assertRaises(TypeError):
            card_title_text(b"x")

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            card_title_text(["a"])

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            card_title_text(True)
