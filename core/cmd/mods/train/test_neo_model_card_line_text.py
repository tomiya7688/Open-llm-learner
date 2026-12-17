import unittest

from neo_model_card_line_text import neo_model_card_line_text


class ModelCardLineTextTest(unittest.TestCase):
    # 正常系: 基本の書式と、前後の空白の扱いを確認する

    def test_basic_line(self):
        self.assertEqual(neo_model_card_line_text("name", "Tomiya"), "- name: Tomiya")

    def test_strips_outer_spaces_only(self):
        # 前後の空白は取り除き、中の空白は残す
        self.assertEqual(neo_model_card_line_text("  key ", " a  b  "), "- key: a  b")

    def test_single_character_boundary(self):
        # 1 文字の key と value は有効な境界値
        self.assertEqual(neo_model_card_line_text("a", "b"), "- a: b")

    # 正常系: 改行の扱い（一行に収める）を確認する

    def test_newlines_become_single_spaces(self):
        self.assertEqual(
            neo_model_card_line_text("k", "a\nb\r\nc\rd"), "- k: a b c d"
        )

    def test_symbols_are_kept_as_is(self):
        # 値の中の「:」や「|」は仕様どおりそのまま残す
        self.assertEqual(neo_model_card_line_text("note", "x: y|z"), "- note: x: y|z")

    # 拒否系: 空の値と型違いを確認する

    def test_empty_or_blank_raises_value_error(self):
        for key, value in [("", "x"), ("k", ""), ("  ", "x"), ("k", "\n\t")]:
            with self.subTest(key=key, value=value):
                with self.assertRaises(ValueError):
                    neo_model_card_line_text(key, value)

    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_card_line_text(1, "x")
        with self.assertRaises(TypeError):
            neo_model_card_line_text("k", None)

    def test_bool_is_not_treated_as_string(self):
        with self.assertRaises(TypeError):
            neo_model_card_line_text(True, "x")


if __name__ == "__main__":
    unittest.main()
