import unittest

from neo_caption_text import caption_text


class CaptionTextTest(unittest.TestCase):
    # 正常系: 前後の空白と連続する空白の整形を確認する

    def test_strip_and_collapse_spaces(self):
        self.assertEqual(caption_text("  猫   が  いる  "), "猫 が いる")

    def test_tab_and_newline_become_single_space(self):
        self.assertEqual(caption_text("A\tB\n\nC"), "A B C")

    def test_empty_and_spaces_only_return_empty(self):
        self.assertEqual(caption_text(""), "")
        self.assertEqual(caption_text(" \n\t "), "")

    # 境界値: 200 文字ちょうどと 201 文字で切り方が変わることを確認する

    def test_exactly_200_chars_is_kept(self):
        text = "a" * 200
        self.assertEqual(caption_text(text), text)

    def test_201_chars_is_truncated_with_ellipsis(self):
        result = caption_text("a" * 201)
        self.assertEqual(len(result), 200)
        self.assertEqual(result, "a" * 199 + "…")

    def test_short_text_is_unchanged(self):
        self.assertEqual(caption_text("夕焼けの海"), "夕焼けの海")

    def test_length_is_counted_after_collapse(self):
        # 余分な空白が消えると 200 文字以下になるため、切らずに返す
        text = "a" + " " * 300 + "b"
        self.assertEqual(caption_text(text), "a b")

    # 型違い: str 以外は TypeError にする

    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            caption_text(None)
        with self.assertRaises(TypeError):
            caption_text(b"abc")


if __name__ == "__main__":
    unittest.main()
