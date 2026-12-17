import unittest

from neo_chat_title_text import EMPTY_TITLE, chat_title_text


class ChatTitleTextTest(unittest.TestCase):
    # 正常系: 改行と連続する空白が 1 つの空白になることを確認する

    def test_newline_becomes_single_space(self):
        self.assertEqual(chat_title_text("hello\nworld"), "hello world")

    def test_runs_of_whitespace_collapse_and_edges_are_trimmed(self):
        self.assertEqual(chat_title_text("  a \t  b  "), "a b")

    def test_full_width_space_is_treated_as_separator(self):
        self.assertEqual(chat_title_text("東京\u3000大阪"), "東京 大阪")

    # 境界値: 20 文字ちょうどと 21 文字の境目で「…」の有無が変わることを確認する

    def test_exactly_twenty_chars_has_no_ellipsis(self):
        text = "ab" * 10
        self.assertEqual(chat_title_text(text), text)

    def test_twenty_one_chars_is_cut_with_ellipsis(self):
        text = "ab" * 10 + "c"
        self.assertEqual(chat_title_text(text), "ab" * 10 + "…")

    def test_empty_and_whitespace_only_return_default_title(self):
        for value in ("", " \n\t ", "\u3000"):
            with self.subTest(value=value):
                self.assertEqual(chat_title_text(value), EMPTY_TITLE)

    def test_default_title_text_is_fixed(self):
        self.assertEqual(EMPTY_TITLE, "新しいチャット")

    # 型エラー: None・数値・bytes は TypeError になることを確認する

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            chat_title_text(None)

    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            chat_title_text(42)
        with self.assertRaises(TypeError):
            chat_title_text(b"title")


if __name__ == "__main__":
    unittest.main()
