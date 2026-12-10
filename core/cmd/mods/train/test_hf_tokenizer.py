#!/usr/bin/env python3
# HF の BPE の符号化と復号を確かめる試験（U307）。小さな tokenizer.json を作って確かめる。
# {"責務":{"HFTokenizerTest":"統合の優先度どおりに符号化されること、語彙に無い文字がバイトに分かれて戻ること、形式の誤りを拒否すること"},
#  "処理":["小さな BPE を作る","符号化して期待の ID を見る","復号して元の文字列に戻ることを見る","形式の誤りを拒否されることを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hf_tokenizer  # noqa: E402
import trainer  # noqa: E402

VOCAB = {"a": 0, "b": 1, "c": 2, "ab": 3, "abc": 4}
MERGES = ["a b", "ab c"]


class HFTokenizerTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダに小さな tokenizer.json を書く"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.path = Path(self._tmp.name) / "tokenizer.json"
        self.path.write_text(json.dumps({"model": {"type": "BPE", "vocab": VOCAB, "merges": MERGES}}),
                             encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_merges_follow_their_priority(self):
        # {"責務":{"test_merges_follow_their_priority":"統合の優先度どおりに、abc は 4 の一語になる"}}
        tok = hf_tokenizer.load(str(self.path))
        self.assertEqual(tok.encode("abc"), [4])
        self.assertEqual(tok.encode("ca"), [2, 0])

    def test_unknown_characters_fall_back_to_bytes_when_available(self):
        # {"責務":{"test_unknown_characters_fall_back_to_bytes_when_available":"語彙に無い文字は、バイトの ID（語彙に在る時）に分かれて戻る"}}
        vocab = dict(VOCAB)
        vocab["<0xC3>"], vocab["<0xA9>"] = 5, 6
        self.path.write_text(json.dumps({"model": {"type": "BPE", "vocab": vocab, "merges": MERGES}}),
                             encoding="utf-8")
        tok = hf_tokenizer.load(str(self.path))
        ids = tok.encode("é")
        self.assertEqual(ids, [5, 6])
        self.assertEqual(tok.decode(ids), "é")
        self.assertEqual(tok.decode(tok.encode("abc")), "abc")

    def test_bad_forms_are_refused(self):
        # {"責務":{"test_bad_forms_are_refused":"BPE でない・語彙や統合が無い形式を拒否する"}}
        self.path.write_text(json.dumps({"model": {"type": "WordPiece", "vocab": VOCAB}}), encoding="utf-8")
        with self.assertRaises(trainer.InputError):
            hf_tokenizer.load(str(self.path))
        self.path.write_text("{ not json", encoding="utf-8")
        with self.assertRaises(trainer.InputError):
            hf_tokenizer.load(str(self.path))
        with self.assertRaises(trainer.InputError):
            hf_tokenizer.load(str(Path(self._tmp.name) / "none.json"))

    def test_heap_merge_matches_the_naive_merge(self):
        # {"責務":{"test_heap_merge_matches_the_naive_merge":"ヒープの統合が、左から最小の優先度を選ぶ素朴な統合と同じ結果になること"}}
        import random
        rnd = random.Random(7)
        alphabet = "abcde"
        pieces = list(alphabet) + ["ab", "cd", "abc", "de", "bcd"]
        merges = [("a", "b"), ("c", "d"), ("ab", "c"), ("d", "e"), ("b", "c"), ("ab", "cd"), ("cd", "e")]
        vocab = {p: i for i, p in enumerate(sorted(set(pieces) | {m[0] + m[1] for m in merges}))}
        data = {"model": {"type": "BPE", "vocab": vocab, "merges": [f"{a} {b}" for a, b in merges]}}
        tok = hf_tokenizer.HFTokenizer(data)

        def naive(toks):
            toks = list(toks)
            while len(toks) > 1:
                best, at = None, None
                for i in range(len(toks) - 1):
                    r = tok.ranks.get((toks[i], toks[i + 1]))
                    if r is not None and (best is None or r < best):
                        best, at = r, i
                if at is None:
                    break
                toks[at:at + 2] = [toks[at] + toks[at + 1]]
            return [tok.vocab[t] for t in toks]

        for _ in range(50):
            text = "".join(rnd.choice(alphabet) for _ in range(rnd.randint(1, 60)))
            parts = list(text)
            self.assertEqual(tok._merge(parts), naive(parts), text)


if __name__ == "__main__":
    unittest.main()
