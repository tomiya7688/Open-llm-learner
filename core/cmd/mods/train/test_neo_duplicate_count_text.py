import unittest

from neo_duplicate_count_text import duplicate_count_text


class DuplicateCountTextTest(unittest.TestCase):
    # 正常系: 2 件目以降の重複を数えることを確認する

    def test_counts_repeats_after_first(self):
        # a が 3 回なので、2 件目と 3 件目の 2 件が重複
        self.assertEqual(duplicate_count_text(["a", "b", "a", "a"]), {"count": 2, "text": "重複 2 件"})

    def test_two_different_repeated_values(self):
        self.assertEqual(duplicate_count_text(["x", "x", "y", "y"])["count"], 2)

    def test_tuple_is_accepted(self):
        self.assertEqual(duplicate_count_text(("a", "a"))["count"], 1)

    # 境界値: 空・一件・大文字小文字の扱いを確認する

    def test_empty_list_is_no_duplicate(self):
        self.assertEqual(duplicate_count_text([]), {"count": 0, "text": "重複なし"})

    def test_single_item_is_no_duplicate(self):
        self.assertEqual(duplicate_count_text(["a"])["text"], "重複なし")

    def test_comparison_is_exact(self):
        # 大文字小文字と末尾の空白は別の値として扱うため重複ではない
        self.assertEqual(duplicate_count_text(["A", "a", "a "])["count"], 0)

    # 拒否系: 型違いを確認する

    def test_rejects_str_as_items(self):
        with self.assertRaises(TypeError):
            duplicate_count_text("aab")

    def test_rejects_non_str_element(self):
        with self.assertRaises(TypeError):
            duplicate_count_text(["a", 1])
        with self.assertRaises(TypeError):
            duplicate_count_text(["a", None])


if __name__ == "__main__":
    unittest.main()
