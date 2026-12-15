#!/usr/bin/env python3
# 長文の分割（chunking）の試験（U3201）。空入力・文の境界・強制的な切り・重ねと拒否を確かめる。
# {"責務":{"ChunkingTest":"長文の分割が上限・重ね・空白の扱い・拒否の条件を守ることを確かめる"},
#  "処理":["空・短い文・文の境界の例を比べる","長い文の強制的な切りを比べる","乱数の文章で、上限・重ね・空白なしの性質を見る","不正な引数が ValueError になることを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chunking  # noqa: E402


class ChunkingTest(unittest.TestCase):
    # {"責務":{"ChunkingTest":"長文の分割の既知の例、性質、拒否の条件を確かめる"},
    #  "処理":["既知の例を比べる","乱数の入力で上限・重ね・空白の性質を見る","不正な引数を渡して ValueError を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}

    def test_empty_and_blank_text_gives_empty_list(self):
        # 空文字列と空白だけの文字列は区間を返さない
        self.assertEqual(chunking.split_chunks("", 5, 1), [])
        self.assertEqual(chunking.split_chunks("   \n\t ", 5, 1), [])

    def test_short_text_is_one_chunk(self):
        # 上限以内の文章は1区間になり、重ねは起きない
        self.assertEqual(chunking.split_chunks("短い文。", 10, 3), ["短い文。"])

    def test_known_example_with_overlap(self):
        # 文の境界で区切り、次の区間の先頭に前の区間の末尾2字を重ねる
        result = chunking.split_chunks("あいうえお。かきくけこ。", 6, 2)
        self.assertEqual(result, ["あいうえお。", "お。かきくけ", "くけこ。"])

    def test_newline_is_a_boundary(self):
        # 改行も文の境界になり、改行の前後で区間が分かれる
        result = chunking.split_chunks("一行目\n二行目", 4, 0)
        self.assertEqual(result, ["一行目\n", "二行目"])

    def test_long_sentence_is_forcibly_cut(self):
        # 境界のない長い文は、上限の字数で強制的に切る
        self.assertEqual(chunking.split_chunks("a" * 10, 4, 0), ["aaaa", "aaaa", "aa"])

    def test_overlap_zero_keeps_all_characters(self):
        # 重ねがなければ、区間を連結すると元の文字列に戻る（空白の無い文章の場合）
        text = "あい。うえ。おか。きく"
        result = chunking.split_chunks(text, 3, 0)
        self.assertEqual("".join(result), text)

    def test_random_text_properties(self):
        # 乱数の文章で、上限以下・空白だけの区間が無い・次の区間が前の末尾で始まる、を確かめる
        rng = random.Random(20261215)
        alphabet = "ab。！？!?．.\n 　"
        for _ in range(200):
            text = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 80)))
            max_chars = rng.randint(1, 12)
            overlap = rng.randint(0, max_chars - 1)
            chunks = chunking.split_chunks(text, max_chars, overlap)
            for chunk in chunks:
                self.assertLessEqual(len(chunk), max_chars)
                self.assertTrue(chunk.strip())
            for prev, nxt in zip(chunks, chunks[1:]):
                if overlap > 0:
                    self.assertTrue(nxt.startswith(prev[-overlap:]))

    def test_rejects_wrong_types(self):
        # 文字列以外の text と、int 以外の上限・重ねは ValueError
        for text in (None, b"abc", 123):
            with self.assertRaises(ValueError):
                chunking.split_chunks(text, 5, 1)
        for max_chars in (5.0, "5", None):
            with self.assertRaises(ValueError):
                chunking.split_chunks("abc", max_chars, 1)
        for overlap in (1.0, "1", None):
            with self.assertRaises(ValueError):
                chunking.split_chunks("abc", 5, overlap)

    def test_rejects_bool(self):
        # bool は int として扱わない
        with self.assertRaises(ValueError):
            chunking.split_chunks("abc", True, 0)
        with self.assertRaises(ValueError):
            chunking.split_chunks("abc", 5, False)

    def test_rejects_out_of_range(self):
        # max_chars は 1 以上、overlap は 0 以上で max_chars 未満
        with self.assertRaises(ValueError):
            chunking.split_chunks("abc", 0, 0)
        with self.assertRaises(ValueError):
            chunking.split_chunks("abc", 5, -1)
        with self.assertRaises(ValueError):
            chunking.split_chunks("abc", 5, 5)
        with self.assertRaises(ValueError):
            chunking.split_chunks("abc", 5, 6)


    def test_overlap_one_less_than_max(self):
        # 重ねが上限より 1 少ない時は、一字ずつずれた区間になることを確かめる
        result = chunking.split_chunks("abcdefghij", 4, 3)
        self.assertEqual(result, ["abcd", "bcde", "cdef", "defg", "efgh", "fghi", "ghij"])
        for prev, nxt in zip(result, result[1:]):
            self.assertLessEqual(len(nxt), 4)
            self.assertTrue(nxt.startswith(prev[-3:]))

    def test_newlines_only_gives_empty_list(self):
        # 改行だけの文章は空白だけの区間として捨て、区間を返さないことを確かめる
        self.assertEqual(chunking.split_chunks("\n\n\n", 5, 1), [])

    def test_newline_inside_text_is_kept(self):
        # 文の途中の空行は区間の中に残り、上限内なら一区間になることを確かめる
        self.assertEqual(chunking.split_chunks("a\n\nb", 10, 0), ["a\n\nb"])


if __name__ == "__main__":
    unittest.main()
