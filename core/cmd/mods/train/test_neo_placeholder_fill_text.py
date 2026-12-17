import unittest

from neo_placeholder_fill_text import neo_placeholder_fill_text


class NeoPlaceholderFillTextTest(unittest.TestCase):
    # 正常系: 置換の結果を確認する

    def test_replaces_single_placeholder(self):
        self.assertEqual(neo_placeholder_fill_text("Hello {name}", "name", "Tomiya"), "Hello Tomiya")

    def test_replaces_all_occurrences(self):
        self.assertEqual(neo_placeholder_fill_text("{x}-{x}", "x", "a"), "a-a")

    def test_keeps_other_placeholders(self):
        self.assertEqual(neo_placeholder_fill_text("{a} {b}", "a", "1"), "1 {b}")

    def test_missing_key_leaves_template_unchanged(self):
        self.assertEqual(neo_placeholder_fill_text("abc", "name", "x"), "abc")

    def test_empty_value_removes_placeholder(self):
        self.assertEqual(neo_placeholder_fill_text("[{v}]", "v", ""), "[]")

    def test_japanese_value_is_inserted(self):
        self.assertEqual(neo_placeholder_fill_text("質問: {input}", "input", "学習"), "質問: 学習")

    def test_value_with_braces_is_not_reprocessed(self):
        self.assertEqual(neo_placeholder_fill_text("{a}", "a", "{b}"), "{b}")

    def test_empty_template_returns_empty(self):
        self.assertEqual(neo_placeholder_fill_text("", "a", "b"), "")

    # 拒否系: 型違いを確認する

    def test_template_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_placeholder_fill_text(None, "a", "b")

    def test_name_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_placeholder_fill_text("{a}", 1, "b")

    def test_value_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_placeholder_fill_text("{a}", "a", 1)

    def test_value_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_placeholder_fill_text("{a}", "a", True)

    def test_name_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_placeholder_fill_text("{a}", b"a", "b")

    def test_template_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_placeholder_fill_text(["{a}"], "a", "b")

    def test_value_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_placeholder_fill_text("{a}", "a", None)

    def test_name_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_placeholder_fill_text("{a}", None, "b")


if __name__ == "__main__":
    unittest.main()
