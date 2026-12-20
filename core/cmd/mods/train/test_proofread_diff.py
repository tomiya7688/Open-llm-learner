"""proofread_diff の試験。標準ライブラリの unittest だけを使う。"""

import unittest

from proofread_diff import proofread_diff


class ProofreadDiffTest(unittest.TestCase):
    # 同一の文字列では差分が空の列になることを確かめる
    def test_identical_returns_empty_list(self):
        self.assertEqual(proofread_diff("abc", "abc"), [])

    # 両方とも空の文字列でも差分が空になることを確かめる
    def test_both_empty_returns_empty_list(self):
        self.assertEqual(proofread_diff("", ""), [])

    # 末尾への挿入が insert として、原文上の位置付きで返ることを確かめる
    def test_insert_at_end(self):
        self.assertEqual(
            proofread_diff("abc", "abcd"),
            [{"op": "insert", "old": "", "new": "d", "start": 3}],
        )

    # 途中の削除が delete として返り、new が空になることを確かめる
    def test_delete_in_middle(self):
        self.assertEqual(
            proofread_diff("abcd", "abd"),
            [{"op": "delete", "old": "c", "new": "", "start": 2}],
        )

    # 文字の置換が replace として、old と new の両方を持つことを確かめる
    def test_replace(self):
        self.assertEqual(
            proofread_diff("cat", "cut"),
            [{"op": "replace", "old": "a", "new": "u", "start": 1}],
        )

    # 複数の差分が原文上の位置順に並ぶことを確かめる
    def test_multiple_edits_in_order(self):
        result = proofread_diff("abcdef", "aXcdYf")
        self.assertEqual(
            result,
            [
                {"op": "replace", "old": "b", "new": "X", "start": 1},
                {"op": "replace", "old": "e", "new": "Y", "start": 4},
            ],
        )

    # 日本語の文字単位の置換で、位置が文字数で数えられることを確かめる
    def test_japanese_replace(self):
        self.assertEqual(
            proofread_diff("今日は晴れです", "今日は雨です"),
            [{"op": "replace", "old": "晴れ", "new": "雨", "start": 3}],
        )

    # 日本語の挿入と削除も、文字単位で返ることを確かめる
    def test_japanese_insert_and_delete(self):
        self.assertEqual(
            proofread_diff("学習する", "学習をする"),
            [{"op": "insert", "old": "", "new": "を", "start": 2}],
        )
        self.assertEqual(
            proofread_diff("東京都大阪府", "東京大阪府"),
            [{"op": "delete", "old": "都", "new": "", "start": 2}],
        )

    # 原文が空のとき、全文が挿入として返ることを確かめる
    def test_empty_original_is_insert(self):
        self.assertEqual(
            proofread_diff("", "あ"),
            [{"op": "insert", "old": "", "new": "あ", "start": 0}],
        )

    # 修正文が空のとき、全文が削除として返ることを確かめる
    def test_empty_revised_is_delete(self):
        self.assertEqual(
            proofread_diff("あい", ""),
            [{"op": "delete", "old": "あい", "new": "", "start": 0}],
        )

    # 原文が str でないとき ValueError になることを確かめる
    def test_type_error_original(self):
        with self.assertRaises(ValueError):
            proofread_diff(None, "abc")
        with self.assertRaises(ValueError):
            proofread_diff(123, "abc")

    # 修正文が str でないとき ValueError になることを確かめる
    def test_type_error_revised(self):
        with self.assertRaises(ValueError):
            proofread_diff("abc", ["a", "b", "c"])
        with self.assertRaises(ValueError):
            proofread_diff("abc", b"abc")


if __name__ == "__main__":
    unittest.main()
