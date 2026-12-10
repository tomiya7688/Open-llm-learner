#!/usr/bin/env python3
# 語彙の統合の規則の整合（U296）の試験。統合の数や語彙の大きさが合わない成果物を読み込み時に拒否することを確かめる。
# {"責務":{"VocabIntegrityTest":"統合の数・語彙の大きさ・tokenizer.json の食い違いを読み込みで拒否することを確かめる"},
#  "処理":["BPE の成果物を学習する","config の語彙の大きさを改ざんして拒否されることを見る","tokenizer.json の統合の数を改ざんして拒否されることを見る","改ざんの無い成果物は読めることを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "seed": 0, "device": "cpu"}


class VocabIntegrityTest(unittest.TestCase):
    # {"責務":{"VocabIntegrityTest":"語彙の整合の拒否を確かめる"},"処理":["一時フォルダを用意する"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"BPE の成果物を作る"},"処理":["テキストを書き、統合の数 8 で学習する"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 60, encoding="utf-8")
        self.model = self.root / "bpe"
        trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(self.model), "steps": 3,
                       "vocab_merges": 8})

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def _tamper(self, name, mutate):
        # {"責務":{"_tamper":"成果物の JSON を改ざんし、別のフォルダに複製する"},"引数":{"name":"フォルダ名","mutate":"辞書を書き換える関数"},"戻り値":{"path":"複製先（文字列）"}}
        dst = self.root / name
        dst.mkdir()
        for f in self.model.iterdir():
            (dst / f.name).write_bytes(f.read_bytes())
        for fname, fn in (("config.json", mutate.get("config")), ("tokenizer.json", mutate.get("tokenizer"))):
            if fn is None:
                continue
            path = dst / fname
            obj = json.loads(path.read_text(encoding="utf-8"))
            fn(obj)
            path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
        return str(dst)

    def test_untampered_loads(self):
        # 改ざんの無い成果物は読める
        trainer.load_model(str(self.model), "cpu")

    def test_wrong_vocab_size_is_refused(self):
        # config の語彙の大きさが統合の数と合わない時は拒否する
        path = self._tamper("vs", {"config": lambda c: c.__setitem__("vocab_size", c["vocab_size"] + 1)})
        with self.assertRaises(trainer.InputError):
            trainer.load_model(path, "cpu")

    def test_merge_count_mismatch_is_refused(self):
        # tokenizer.json の統合の数が config と合わない時は拒否する
        path = self._tamper("mm", {"tokenizer": lambda t: t.__setitem__("merges", t["merges"][:-1])})
        with self.assertRaises(trainer.InputError):
            trainer.load_model(path, "cpu")


if __name__ == "__main__":
    unittest.main()
