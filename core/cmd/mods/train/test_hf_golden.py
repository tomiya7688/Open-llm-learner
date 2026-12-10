#!/usr/bin/env python3
# HF トークナイザの固定の対応表（ゴールデン）試験（U321）。llama.cpp が無い環境でも、同じ入力に同じ ID が出ることを確かめる。
# {"責務":{"HFGoldenTest":"固定の入力と期待の ID の対応が変わらないこと、符号化して復号すると元に戻ること"},
#  "処理":["小さな BPE を作る","固定の文字列と期待の ID を比べる","復号して元に戻るかを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hf_tokenizer  # noqa: E402

# 語彙と統合の規則は固定。期待の ID はこの規則から手で導いた値。
VOCAB = {"a": 0, "b": 1, "c": 2, "ab": 3, "abc": 4, " ": 5, "bc": 6}
MERGES = ["a b", "ab c", "b c"]

# (入力, 期待の ID)。統合の優先度: a+b → ab、ab+c → abc が先、b+c は後。
GOLDEN = [
    ("abc", [4]),
    ("ab", [3]),
    ("bc", [6]),
    ("abcabc", [4, 4]),
    ("a c", [0, 5, 2]),
    ("ca", [2, 0]),
]


class HFGoldenTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダに固定の tokenizer.json を書く"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.path = Path(self._tmp.name) / "tokenizer.json"
        self.path.write_text(json.dumps({"model": {"type": "BPE", "vocab": VOCAB, "merges": MERGES}}),
                             encoding="utf-8")
        self.tok = hf_tokenizer.load(str(self.path))

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_golden_ids_do_not_change(self):
        # {"責務":{"test_golden_ids_do_not_change":"固定の入力ごとに、期待の ID が一致する"}}
        for text, want in GOLDEN:
            with self.subTest(text=text):
                self.assertEqual(self.tok.encode(text), want)

    def test_decode_round_trips_golden_inputs(self):
        # {"責務":{"test_decode_round_trips_golden_inputs":"期待の ID を復号すると、元の文字列に戻る"}}
        for text, ids in GOLDEN:
            with self.subTest(text=text):
                self.assertEqual(self.tok.decode(ids), text)


if __name__ == "__main__":
    unittest.main()
