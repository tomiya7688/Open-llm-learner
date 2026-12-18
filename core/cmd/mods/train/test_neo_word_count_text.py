import unittest

from neo_word_count_text import word_count_text


class WordCountTextTest(unittest.TestCase):
    # 正常系: 空白区切りの語数を「N 語」の形にする

    def test_counts_simple_words(self):
        self.assertEqual(word_count_text("one two three"), "3 語")

    def test_single_word(self):
        self.assertEqual(word_count_text("hello"), "1 語")

    def test_empty_string_is_zero(self):
        self.assertEqual(word_count_text(""), "0 語")

    def test_only_spaces_is_zero(self):
        self.assertEqual(word_count_text("   "), "0 語")

    def test_collapses_consecutive_spaces(self):
        self.assertEqual(word_count_text("a   b"), "2 語")

    def test_newline_and_tab_are_separators(self):
        self.assertEqual(word_count_text("a\nb\tc"), "3 語")

    def test_leading_and_trailing_spaces_ignored(self):
        self.assertEqual(word_count_text("  a b  "), "2 語")

    def test_full_width_space_is_separator(self):
        self.assertEqual(word_count_text("東京\u3000大阪"), "2 語")

    # 異常系: 型違いは TypeError

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            word_count_text(None)

    def test_rejects_int(self):
        with self.assertRaises(TypeError):
            word_count_text(3)

    def test_rejects_bytes(self):
        with self.assertRaises(TypeError):
            word_count_text(b"a b")

    def test_rejects_list_of_words(self):
        with self.assertRaises(TypeError):
            word_count_text(["a", "b"])

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            word_count_text(False)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            word_count_text(2.0)

    def test_rejects_set(self):
        with self.assertRaises(TypeError):
            word_count_text({"a"})

    def test_rejects_dict(self):
        with self.assertRaises(TypeError):
            word_count_text({"a": 1})


if __name__ == "__main__":
    unittest.main()
