#!/usr/bin/env python3
# BPE の規則の学習の試験。対の数えを差分で更新する学習が、毎回数え直す基準の方法と同じ規則を返すことを確かめる。
# {"責務":{"BpeLearnTest":"差分で数える学習が、基準の方法と同じ規則を返し、空や短すぎる入力で止まることを確かめる"},
#  "処理":["基準の方法（毎回数え直す）を、試験の中に置く","ランダムな入力で規則を比べる","数える対が無い入力で、規則が空になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import random
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402


def reference_learn(raw, n, pre="gpt2"):
    # {"責務":{"reference_learn":"毎回の対の数えから規則を作る（基準の方法）"},"引数":{"raw":"バイト列","n":"規則の数","pre":"区切りの方法"},"戻り値":"規則の一覧"}
    chunks = trainer.pre_chunks(list(raw[:trainer.BPE_SAMPLE_BYTES]), pre)
    merges = []
    for i in range(n):
        counts = Counter()
        for seq in chunks:
            counts.update(zip(seq, seq[1:]))
        if not counts:
            break
        pair, count = max(counts.items(), key=lambda kv: (kv[1], -kv[0][0], -kv[0][1]))
        if count < 2:
            break
        merges.append([pair[0], pair[1]])
        chunks = [trainer.merge_pair(seq, pair, trainer.VOCAB + i) for seq in chunks]
    return merges


class BpeLearnTest(unittest.TestCase):
    # {"責務":{"BpeLearnTest":"BPE の規則の学習"},"処理":["各試験を行う"],"引数":[],"戻り値":[],"副作用":{}}

    def test_matches_reference_on_random_inputs(self):
        # ランダムな入力で、差分で数える学習と基準の方法は同じ規則を返す
        rng = random.Random(5)
        for _ in range(30):
            raw = bytes(rng.choice(b"the cat sat. ab") for _ in range(rng.randint(10, 400)))
            self.assertEqual(trainer.learn_merges(raw, 20), reference_learn(raw, 20))

    def test_no_repeated_pair_gives_no_rules(self):
        # 二度以上現れる対が無い入力では、規則は作られない
        self.assertEqual(trainer.learn_merges(b"abcdefg", 10), [])


if __name__ == "__main__":
    unittest.main()
