#!/usr/bin/env python3
# バイトペア符号化（BPE）の規則の決め方と、符号化・復号の往復を確かめる試験。
# {"責務":{"BpeTest":"統合の規則が決定的で、符号化と復号が往復し、頻度の高い対から統合されることを確かめる"},
#  "処理":["学習・符号化・復号の関数を、小さな入力で直接呼んで照らす"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402


# {"責務":{"raw_of":"文字列を、学習の関数に渡すバイトの列（list of int）にする"},
#  "引数":{"text":"文字列"},"戻り値":{"raw":"UTF-8 のバイトの列（list of int）"}}
def raw_of(text):
    return list(text.encode("utf-8"))


class BpeTest(unittest.TestCase):
    # {"責務":{"test_zero_merges_is_identity":"統合の数が 0 なら、符号化は元のバイトの列そのままになることを確かめる"}}
    def test_zero_merges_is_identity(self):
        raw = torch.tensor(raw_of("hello 猫"), dtype=torch.long)
        ids = trainer.encode_bpe(raw, [])
        self.assertEqual(ids.tolist(), raw.tolist())
        self.assertEqual(trainer.decode_bpe(ids.tolist(), []), "hello 猫".encode("utf-8"))

    # {"責務":{"test_learning_is_deterministic":"同じ入力からは、同じ統合の規則が決まることを確かめる"}}
    def test_learning_is_deterministic(self):
        data = raw_of("abcabcabcxyzxyz" * 20)
        self.assertEqual(trainer.learn_merges(data, 5), trainer.learn_merges(data, 5))

    # {"責務":{"test_most_frequent_pair_first":"最も多い対が、最初の統合の規則になることを確かめる"}}
    def test_most_frequent_pair_first(self):
        # "ab" は 30 回、"cd" は 10 回出る。最初の規則は "ab" になるはず
        merges = trainer.learn_merges(raw_of("ab" * 30 + "cd" * 10), 2)
        self.assertEqual(merges[0], [ord("a"), ord("b")])

    # {"責務":{"test_ties_pick_smaller_pair":"同じ頻度の対は、番号の小さい対が先に選ばれることを確かめる"}}
    def test_ties_pick_smaller_pair(self):
        merges = trainer.learn_merges(raw_of("ab" * 10 + "cd" * 10), 1)
        self.assertEqual(merges[0], [ord("a"), ord("b")])

    # {"責務":{"test_merges_shorten_and_round_trip":"統合で列が短くなり、復号すると元のバイトに戻ることを確かめる"}}
    def test_merges_shorten_and_round_trip(self):
        text = "the quick brown fox jumps over the lazy dog. 猫が好き。" * 5
        raw = raw_of(text)
        merges = trainer.learn_merges(raw, 20)
        self.assertEqual(len(merges), 20)
        ids = trainer.encode_bpe(torch.tensor(raw, dtype=torch.long), merges)
        self.assertLess(len(ids), len(raw))
        self.assertEqual(trainer.decode_bpe(ids.tolist(), merges), text.encode("utf-8"))

    # {"責務":{"test_new_ids_follow_byte_range":"統合で作る番号は、256 から順に並ぶことを確かめる"}}
    def test_new_ids_follow_byte_range(self):
        merges = trainer.learn_merges(raw_of("aaaa" * 10), 3)
        ids = trainer.encode_bpe(torch.tensor(raw_of("aaaa" * 10), dtype=torch.long), merges)
        self.assertTrue(all(0 <= i < trainer.VOCAB + len(merges) for i in ids.tolist()))
        # 繰り返す "aaaa" は、最後に作られた番号（語彙の末尾）まで統合される
        self.assertIn(trainer.VOCAB + len(merges) - 1, ids.tolist())

    # {"責務":{"test_learning_stops_without_repeats":"繰り返しの無い対しか無いと、規則は作られないことを確かめる"}}
    def test_learning_stops_without_repeats(self):
        self.assertEqual(trainer.learn_merges(raw_of("abcdef"), 5), [])

    # {"責務":{"test_only_training_prefix_is_used":"学習に使うのは先頭の上限までのバイトだけになることを確かめる"}}
    def test_only_training_prefix_is_used(self):
        # 上限より後ろにしか繰り返しの無い対が無いデータは、上限の内側の規則だけで決まる
        head = raw_of("xy" * (trainer.BPE_SAMPLE_BYTES // 2))
        tail = raw_of("qr" * 50)
        self.assertEqual(trainer.learn_merges(head + tail, 1), trainer.learn_merges(head, 1))



class BpeRoundTripPropertyTest(unittest.TestCase):
    # {"責務":{"BpeRoundTripPropertyTest":"乱数の入力で、符号化と復号の往復・語彙の範囲・規則の数の上限を確かめる"},
    #  "処理":["固定の乱数の種で、いくつかのバイト列を作る","規則を学習し、符号化して復号が元に戻ることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}

    def test_random_bytes_round_trip(self):
        # 固定の種の乱数で、短いバイト列（繰り返しの多い字母）から規則を学習し、往復を確かめる
        import random

        rng = random.Random(20240601)
        for _ in range(20):
            length = rng.randint(1, 300)
            raw = [rng.choice([0, 1, 2, 97, 98, 255]) for _ in range(length)]
            n = rng.randint(0, 40)
            merges = trainer.learn_merges(raw, n)
            self.assertLessEqual(len(merges), n)
            ids = trainer.encode_bpe(torch.tensor(raw, dtype=torch.long), merges)
            self.assertEqual(trainer.decode_bpe(ids.tolist(), merges), bytes(raw))

    def test_ids_stay_inside_vocab(self):
        # 符号化の結果は、語彙（256 + 規則の数）の範囲に収まることを確かめる
        raw = raw_of("abcabcabc" * 30)
        merges = trainer.learn_merges(raw, 10)
        ids = trainer.encode_bpe(torch.tensor(raw, dtype=torch.long), merges).tolist()
        self.assertTrue(all(0 <= v < trainer.VOCAB + len(merges) for v in ids))
        self.assertLess(len(ids), len(raw))


if __name__ == "__main__":
    unittest.main()
