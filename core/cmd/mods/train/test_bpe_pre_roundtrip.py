#!/usr/bin/env python3
# 区切り（gpt2）を通した BPE の往復を確かめる試験（U248）。日本語・絵文字・壊れた UTF-8 を含む入力で、符号化して戻すと元のバイト列に一致することを見る。
# {"責務":{"BpePreRoundTripTest":"gpt2 の区切りを挟んだ符号化と復号が、日本語・絵文字・壊れたバイト列で元に戻ることを確かめる"},
#  "処理":["学習データで統合の規則を決める","入力を符号化して復号し、元のバイト列と比べる","統合の数を変えても一致することを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

CORPUS = ("日本語の文章です。ことばを学びます。🙂 hello world, hello there. " * 30).encode("utf-8")
SAMPLES = [
    "日本語の文章です。".encode("utf-8"),
    "絵文字 🙂🙂 と英語 hello".encode("utf-8"),
    b"\xff\xfe broken \xc3 utf8 \xe3\x81",
    b"",
]


class BpePreRoundTripTest(unittest.TestCase):
    # {"責務":{"BpePreRoundTripTest":"gpt2 の区切りを挟んだ往復を、統合の数を変えて確かめる"},"処理":["学習データから規則を決める","入力ごとに符号化と復号の一致を見る"],"引数":[],"戻り値":[]}

    def _roundtrip(self, raw, merges):
        # {"責務":{"_roundtrip":"符号化して復号し、元のバイト列を返す"},"引数":{"raw":"バイト列","merges":"統合の規則"},"戻り値":{"back":"復号したバイト列"}}
        ids = trainer.encode_bpe(torch.tensor(list(raw), dtype=torch.long), merges, pre="gpt2")
        return trainer.decode_bpe(ids.tolist(), merges)

    def test_round_trip_with_gpt2_pre_split(self):
        # 統合の数を 0・20・60 にして、どのサンプルも元に戻ることを確かめる
        for n in (0, 20, 60):
            merges = trainer.learn_merges(list(CORPUS), n, pre="gpt2")
            for raw in SAMPLES:
                with self.subTest(n=n, sample=raw[:12]):
                    self.assertEqual(self._roundtrip(raw, merges), raw)

    def test_more_merges_never_lengthen_the_output(self):
        # 統合を増やすと、同じ入力の符号の数は増えない
        raw = SAMPLES[0]
        counts = []
        for n in (0, 20, 60):
            merges = trainer.learn_merges(list(CORPUS), n, pre="gpt2")
            counts.append(len(trainer.encode_bpe(torch.tensor(list(raw), dtype=torch.long), merges, pre="gpt2")))
        self.assertLessEqual(counts[2], counts[1])
        self.assertLessEqual(counts[1], counts[0])


if __name__ == "__main__":
    unittest.main()
