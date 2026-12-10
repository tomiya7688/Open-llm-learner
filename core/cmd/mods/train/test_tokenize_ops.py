#!/usr/bin/env python3
# tokenize / detokenize の op を確かめる試験。小さな tokenizer.json を一時フォルダに置いて往復を見る。
# {"責務":{"TokenizeOpsTest":"文字列と ID の往復、tokenizer.json が無い時と ID が不正な時の拒否を確かめる"},
#  "処理":["小さな tokenizer.json を作る","tokenize で ID にする","detokenize で元の文字列に戻る","不正な入力を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

VOCAB = {"a": 0, "b": 1, "c": 2, "ab": 3, "abc": 4, "<0xC3>": 5, "<0xA9>": 6}
MERGES = ["a b", "ab c"]


class TokenizeOpsTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダに tokenizer.json を書く"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        (self.dir / "tokenizer.json").write_text(
            json.dumps({"model": {"type": "BPE", "vocab": VOCAB, "merges": MERGES}}), encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_round_trip(self):
        # {"責務":{"test_round_trip":"tokenize の結果を detokenize すると元の文字列に戻る"}}
        ids = trainer.OPS["tokenize"]({"model_dir": str(self.dir), "text": "abc"})["ids"]
        self.assertEqual(ids, [4])
        text = trainer.OPS["detokenize"]({"model_dir": str(self.dir), "ids": ids})["text"]
        self.assertEqual(text, "abc")
        ids2 = trainer.OPS["tokenize"]({"model_dir": str(self.dir), "text": "é"})["ids"]
        self.assertEqual(trainer.OPS["detokenize"]({"model_dir": str(self.dir), "ids": ids2})["text"], "é")

    def test_missing_file_and_bad_ids_are_refused(self):
        # {"責務":{"test_missing_file_and_bad_ids_are_refused":"tokenizer.json が無い時と、ID が整数でない時を拒否する"}}
        empty = Path(self._tmp.name) / "empty"
        empty.mkdir()
        with self.assertRaises(trainer.InputError):
            trainer.OPS["tokenize"]({"model_dir": str(empty), "text": "a"})
        with self.assertRaises(trainer.InputError):
            trainer.OPS["detokenize"]({"model_dir": str(self.dir), "ids": ["x"]})
        with self.assertRaises(trainer.InputError):
            trainer.OPS["detokenize"]({"model_dir": str(self.dir), "ids": [True]})


if __name__ == "__main__":
    unittest.main()
