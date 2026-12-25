"""issue140_segment の unittest。既知値、境界、異常入力を確認します。"""

import unittest

from issue140_segment import (
    char_class,
    class_boundaries,
    hierarchical_split,
    split_by_boundaries,
)


class SplitByBoundariesTest(unittest.TestCase):
    # 閾値以上の位置の直後で区切ることを確認する。
    def test_cuts_after_scores_at_or_above_threshold(self):
        # 位置 1 のスコアは「b」と「c」の間なので、「b」の直後で区切る。
        self.assertEqual(split_by_boundaries("abcd", [0.0, 1.0, 0.0], 0.5), ["ab", "cd"])

    # 閾値ちょうどの値も区切りとして扱うことを確認する。
    def test_threshold_equal_is_cut(self):
        self.assertEqual(split_by_boundaries("abc", [0.5, 0.4], 0.5), ["a", "bc"])

    # 境界が無い時は元の文字列 1 つだけを返すことを確認する。
    def test_no_boundary_returns_whole_text(self):
        self.assertEqual(split_by_boundaries("abc", [0.0, 0.0], 0.5), ["abc"])

    # 全ての位置で区切ると 1 文字ずつになることを確認する。
    def test_all_boundaries_give_single_characters(self):
        self.assertEqual(split_by_boundaries("abc", [1.0, 1.0], 0.0), ["a", "b", "c"])

    # 空文字では空リストを返すことを確認する。
    def test_empty_text_returns_empty_list(self):
        self.assertEqual(split_by_boundaries("", [], 0.5), [])

    # 空文字なのにスコアがある時は ValueError になることを確認する。
    def test_empty_text_with_scores_raises(self):
        with self.assertRaises(ValueError):
            split_by_boundaries("", [0.5], 0.5)

    # スコアの長さが len(text)-1 と違う時は ValueError になることを確認する。
    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            split_by_boundaries("abc", [0.0], 0.5)

    # 閾値が 0 から 1 の範囲外の時は ValueError になることを確認する。
    def test_threshold_out_of_range_raises(self):
        with self.assertRaises(ValueError):
            split_by_boundaries("ab", [0.0], 1.5)


class CharClassTest(unittest.TestCase):
    # 各文字クラスの代表的な文字を判定できることを確認する。
    def test_representative_characters(self):
        self.assertEqual(char_class("あ"), "hiragana")
        self.assertEqual(char_class("ア"), "katakana")
        self.assertEqual(char_class("漢"), "kanji")
        self.assertEqual(char_class("7"), "digit")
        self.assertEqual(char_class("a"), "latin")
        self.assertEqual(char_class(" "), "space")
        self.assertEqual(char_class("。"), "other")

    # 文字クラスの範囲の境界値が正しく分類されることを確認する。
    def test_range_edges(self):
        self.assertEqual(char_class("\u3040"), "hiragana")
        self.assertEqual(char_class("\u309F"), "hiragana")
        self.assertEqual(char_class("\u30A0"), "katakana")
        self.assertEqual(char_class("\u30FF"), "katakana")
        self.assertEqual(char_class("\u4E00"), "kanji")
        self.assertEqual(char_class("\u9FFF"), "kanji")

    # 2 文字以上の文字列は ValueError になることを確認する。
    def test_multi_character_raises(self):
        with self.assertRaises(ValueError):
            char_class("ab")

    # 空文字は ValueError になることを確認する。
    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            char_class("")


class ClassBoundariesTest(unittest.TestCase):
    # 文字クラスが変わる位置だけ 1.0 になることを確認する。
    def test_scores_mark_class_changes(self):
        self.assertEqual(class_boundaries("あいアa"), [0.0, 1.0, 1.0])

    # 空文字では空リストを返すことを確認する。
    def test_empty_text(self):
        self.assertEqual(class_boundaries(""), [])

    # 1 文字では境界が無いことを確認する。
    def test_single_character(self):
        self.assertEqual(class_boundaries("あ"), [])


class HierarchicalSplitTest(unittest.TestCase):
    # クラスの変化で区切り、長い塊は 4 文字ずつに分けることを確認する。
    def test_mixed_text(self):
        self.assertEqual(
            hierarchical_split("あいうえおアイ"),
            [["あいうえ", "お"], ["アイ"]],
        )

    # 各塊が最大 4 文字であることを確認する。
    def test_group_length_at_most_four(self):
        result = hierarchical_split("漢字漢字漢字漢字漢")
        for piece in result:
            for group in piece:
                self.assertLessEqual(len(group), 4)

    # 空文字では空リストを返すことを確認する。
    def test_empty_text(self):
        self.assertEqual(hierarchical_split(""), [])

    # 連結すると元の文字列に戻ることを確認する。
    def test_round_trip_keeps_text(self):
        text = "Hello、世界123 カタカナ"
        joined = "".join("".join(piece) for piece in hierarchical_split(text))
        self.assertEqual(joined, text)

    # 空白と記号が 1 つの塊にまとまることを確認する。
    def test_space_and_other_grouped(self):
        self.assertEqual(hierarchical_split("a  。"), [["a"], ["  "], ["。"]])

    # 文字列以外の入力で TypeError になることを確認する。
    def test_non_string_raises(self):
        with self.assertRaises(TypeError):
            hierarchical_split(123)


if __name__ == "__main__":
    unittest.main()
