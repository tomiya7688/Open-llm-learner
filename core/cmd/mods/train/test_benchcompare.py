#!/usr/bin/env python3
# 評価の比較表（benchcompare）の試験。困惑度の昇順と最良の決まり方、入力の誤りの拒否を確かめる。
# {"責務":{"BenchCompareTest":"並び順と最良、重複・件数・型の拒否、存在しない成果物の拒否を確かめる"},
#  "処理":["種の異なるバイトの成果物を二つと固定の文章を作る","比較表が困惑度の昇順で、最良が先頭であることを見る","入力の誤りが trainer.InputError で拒否されることを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import benchcompare  # noqa: E402
import trainer  # noqa: E402

CTX = 32
CFG = {"format": "open-llm-learner.language-model", "arch": "transformer", "d_model": 16, "n_layer": 1,
       "n_head": 2, "context": CTX, "vocab_size": 256, "vocab_merges": 0, "pre_tokenizer": "none",
       "tokenizer": "bytes"}
TEXT = "評価の比較表の試験に使う固定の文章です。同じ文章なら同じ困惑度を返します。 " * 6


class BenchCompareTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダに、種の違うバイトの成果物二つと固定の文章を作る"}}
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name)
        self.dirs = []
        for i, seed in enumerate([0, 1]):
            model_dir = root / f"model{i}"
            model_dir.mkdir()
            torch.manual_seed(seed)
            torch.save(trainer.make_model(dict(CFG)).state_dict(), model_dir / "model.pt")
            (model_dir / "config.json").write_text(json.dumps(CFG), encoding="utf-8")
            self.dirs.append(str(model_dir))
        self.text = root / "fixed.txt"
        self.text.write_text(TEXT, encoding="utf-8")
        self.base = {"model_dirs": list(self.dirs), "dataset": str(self.text)}

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_rows_are_sorted_and_best_is_first(self):
        # {"責務":{"test_rows_are_sorted_and_best_is_first":"困惑度の昇順と、最良が先頭の行であることを確かめる"}}
        out = benchcompare.compare_benchmarks(self.base)
        ppls = [r["perplexity"] for r in out["rows"]]
        self.assertEqual(ppls, sorted(ppls))
        self.assertEqual(sorted(r["model_dir"] for r in out["rows"]), sorted(self.dirs))
        self.assertEqual(out["best"], out["rows"][0]["model_dir"])
        self.assertEqual(set(out["rows"][0]), {"model_dir", "perplexity", "loss", "count", "dataset_sha256"})

    def test_duplicate_model_dir_is_refused(self):
        # {"責務":{"test_duplicate_model_dir_is_refused":"同じ成果物を二度入れると拒否する"}}
        req = dict(self.base, model_dirs=[self.dirs[0], self.dirs[0]])
        with self.assertRaises(trainer.InputError):
            benchcompare.compare_benchmarks(req)

    def test_empty_or_too_many_is_refused(self):
        # {"責務":{"test_empty_or_too_many_is_refused":"空の一覧と 9 件の一覧を拒否する"}}
        with self.assertRaises(trainer.InputError):
            benchcompare.compare_benchmarks(dict(self.base, model_dirs=[]))
        nine = [f"{self.dirs[0]}_{i}" for i in range(9)]
        with self.assertRaises(trainer.InputError):
            benchcompare.compare_benchmarks(dict(self.base, model_dirs=nine))

    def test_non_string_entry_is_refused(self):
        # {"責務":{"test_non_string_entry_is_refused":"文字列でない要素と空の要素を拒否する"}}
        for bad in [[self.dirs[0], 3], [self.dirs[0], ""], [None]]:
            with self.subTest(bad=bad):
                with self.assertRaises(trainer.InputError):
                    benchcompare.compare_benchmarks(dict(self.base, model_dirs=bad))

    def test_missing_model_dir_reports_error(self):
        # {"責務":{"test_missing_model_dir_reports_error":"存在しない成果物は trainer.InputError で、その名前を含めて伝える"}}
        missing = str(Path(self._tmp.name) / "no_such_model")
        req = dict(self.base, model_dirs=[self.dirs[0], missing])
        with self.assertRaises(trainer.InputError) as cm:
            benchcompare.compare_benchmarks(req)
        self.assertIn(missing, str(cm.exception))


if __name__ == "__main__":
    unittest.main()
