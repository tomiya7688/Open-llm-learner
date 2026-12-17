import unittest

from neo_slug_text import neo_slug_text


class SlugTextTest(unittest.TestCase):
    # 正常系: 基本の変換（大文字化・区切りの置換）を確認する

    def test_spaces_become_dash_and_lowercase(self):
        self.assertEqual(neo_slug_text("Hello World"), "hello-world")

    def test_underscore_becomes_dash(self):
        self.assertEqual(neo_slug_text("a_b c"), "a-b-c")

    def test_ascii_letters_and_digits_are_kept(self):
        self.assertEqual(neo_slug_text("ABC123"), "abc123")

    def test_single_character_boundary(self):
        # 1 文字の英数字は有効な境界値
        self.assertEqual(neo_slug_text("A"), "a")

    # 正常系: 捨てる文字・連続する区切り・前後の区切りの扱いを確認する

    def test_runs_of_separators_collapse_and_edges_are_trimmed(self):
        self.assertEqual(neo_slug_text("  a   b  "), "a-b")
        self.assertEqual(neo_slug_text("--x--"), "x")
        self.assertEqual(neo_slug_text("a - b"), "a-b")

    def test_symbols_are_dropped_without_separator(self):
        # 記号は区切りにせず捨てる
        self.assertEqual(neo_slug_text("a!!b"), "ab")

    def test_full_width_space_is_a_separator(self):
        self.assertEqual(neo_slug_text("a\u3000b"), "a-b")

    def test_only_ascii_uppercase_is_lowered(self):
        # 非 ASCII の大文字小文字変換で ASCII 文字が混ざらないことを確認する（ケルビン記号は K と同じに見えるが捨てる）
        self.assertEqual(neo_slug_text("x\u212a"), "x")

    # 拒否系: 空になる入力と型違いを確認する

    def test_empty_result_raises_value_error(self):
        for text in ["", "   ", "!!!", "日本語", "\u212a"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    neo_slug_text(text)

    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_slug_text(1)
        with self.assertRaises(TypeError):
            neo_slug_text(None)


if __name__ == "__main__":
    unittest.main()
