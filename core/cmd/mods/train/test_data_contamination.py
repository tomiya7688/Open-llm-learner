# find_duplicates の試験（Issue #145）。重複なし、空白違い、大文字小文字違い、非文字列の拒否を確かめる。
# 外部への通信・ファイルの読み書きは行わない。
# {"責務":{"module":"data_contamination.find_duplicates の正しさを試験する"},
#  "処理":["重複が無い列は空の列を返す","空白の違いを重複として検出する","大文字小文字の違いを重複として検出する","非文字列の要素は TypeError にする"],
#  "補足":"試験は標準ライブラリの unittest だけを使う。"}
import unittest

from data_contamination import find_duplicates


# {"責務":{"TestFindDuplicates":"find_duplicates の振る舞いを確かめる試験をまとめる"},
#  "処理":["重複が無い時の結果を確かめる","空白や大文字小文字の違いを確かめる","非文字列の拒否を確かめる"],
#  "補足":"各試験は独立して動く。"}
class TestFindDuplicates(unittest.TestCase):
    # 重複が無い列では、空の列が返ることを確かめる
    def test_no_duplicates_returns_empty(self):
        self.assertEqual(find_duplicates(["りんご", "みかん", "ぶどう"]), [])

    # 空の列でも空の列が返ることを確かめる
    def test_empty_input_returns_empty(self):
        self.assertEqual(find_duplicates([]), [])

    # 空白の数や前後の空白だけが違う文字列が、同じ組になることを確かめる
    def test_whitespace_difference_is_duplicate(self):
        texts = ["hello  world", "x", " hello world ", "hello\tworld", "y"]
        self.assertEqual(find_duplicates(texts), [[0, 2, 3]])

    # 大文字と小文字だけが違う文字列が、同じ組になることを確かめる
    def test_case_difference_is_duplicate(self):
        texts = ["Hello", "world", "HELLO", "hello"]
        self.assertEqual(find_duplicates(texts), [[0, 2, 3]])

    # 全角英数や互換文字が NFKC で同じになる時も重複として扱うことを確かめる
    def test_nfkc_fullwidth_is_duplicate(self):
        self.assertEqual(find_duplicates(["ＡＢＣ", "abc"]), [[0, 1]])

    # 複数の組があるとき、先頭の位置の昇順で返ることを確かめる
    def test_multiple_groups_sorted_by_first_index(self):
        texts = ["a", "B", "A", "b", "c", "C"]
        self.assertEqual(find_duplicates(texts), [[0, 2], [1, 3], [4, 5]])

    # 文字列でない要素があれば TypeError になることを確かめる
    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            find_duplicates(["ok", 1])
        with self.assertRaises(TypeError):
            find_duplicates(["ok", None])


if __name__ == "__main__":
    unittest.main()
