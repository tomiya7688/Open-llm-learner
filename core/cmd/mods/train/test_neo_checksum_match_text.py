import unittest

from neo_checksum_match_text import checksum_match_text


class ChecksumMatchTextTest(unittest.TestCase):
    # 正常系: 同じ値は一致、違う値は不一致になることを確認する

    def test_same_hash_matches(self):
        self.assertEqual(
            checksum_match_text("abc123", "abc123"),
            {"match": True, "text": "一致"},
        )

    def test_different_hash_does_not_match(self):
        self.assertEqual(
            checksum_match_text("abc123", "abc124"),
            {"match": False, "text": "不一致"},
        )

    # 境界値: 大文字小文字は同一扱い、空白は別物として扱うことを確認する

    def test_case_is_ignored(self):
        self.assertEqual(checksum_match_text("ABCDEF", "abcdef")["text"], "一致")

    def test_whitespace_is_not_removed(self):
        # 空白は除去しないので、末尾の空白の違いは不一致になる
        self.assertFalse(checksum_match_text("abc ", "abc")["match"])

    def test_single_character_difference_is_detected(self):
        self.assertFalse(checksum_match_text("a", "b")["match"])

    # 値エラー: どちらかが空文字なら ValueError になることを確認する

    def test_empty_left_raises_value_error(self):
        with self.assertRaises(ValueError):
            checksum_match_text("", "abc")

    def test_empty_right_raises_value_error(self):
        with self.assertRaises(ValueError):
            checksum_match_text("abc", "")

    def test_both_empty_raises_value_error(self):
        # 両方空でも一致とは扱わず、値の不正として拒否する
        with self.assertRaises(ValueError):
            checksum_match_text("", "")

    # 型エラー: str 以外は TypeError になることを確認する

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            checksum_match_text(None, "abc")

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            checksum_match_text(b"abc", "abc")


if __name__ == "__main__":
    unittest.main()
