#!/usr/bin/env python3
# BPE の高速版（bpe_fast.py）の試験。逐次の規則の結果と一致すること、重なる対（aaa）の扱い、空の入力を確かめる。
# {"責務":{"BpeFastTest":"連結リストによる符号化が、規則の順に当てた逐次の結果と一致することを確かめる"},
#  "処理":["ランダムな入力と規則で、逐次の結果と比べる","重なる対（aa の連続）を左から統合することを確かめる","空の入力を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpe_fast  # noqa: E402
import trainer  # noqa: E402


def sequential(seq, merges):
    # {"責務":{"sequential":"規則を順に、列全体へ当てる（基準の結果）"},"引数":{"seq":"列","merges":"規則"},"戻り値":"番号の列"}
    for i, pair in enumerate(merges):
        seq = trainer.merge_pair(seq, (pair[0], pair[1]), trainer.VOCAB + i)
    return seq


class BpeFastTest(unittest.TestCase):
    # {"責務":{"BpeFastTest":"BPE の高速版の一致"},"処理":["各試験を行う"],"引数":[],"戻り値":[],"副作用":{}}

    def test_matches_sequential_on_random_inputs(self):
        # ランダムな入力と規則で、基準の結果と一致する
        rng = random.Random(3)
        for _ in range(200):
            raw = [rng.choice(b"ab c") for _ in range(rng.randint(0, 60))]
            merges = [(rng.randint(0, 260), rng.randint(0, 260)) for _ in range(rng.randint(0, 12))]
            self.assertEqual(bpe_fast.encode_seq_fast(raw, merges), sequential(raw, merges))

    def test_overlapping_pair_is_merged_from_the_left(self):
        # 「aaa」に対 (a,a) を当てると、左から「aa」と「a」になる（重ならない）
        a = ord("a")
        self.assertEqual(bpe_fast.encode_seq_fast([a, a, a], [(a, a)]),
                         [trainer.VOCAB + 0, a])

    def test_empty_input_gives_empty_output(self):
        # 空の入力は空の列
        self.assertEqual(bpe_fast.encode_seq_fast([], [(1, 2)]), [])


if __name__ == "__main__":
    unittest.main()
