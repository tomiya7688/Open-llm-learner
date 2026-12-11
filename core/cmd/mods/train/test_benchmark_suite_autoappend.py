#!/usr/bin/env python3
# benchmark_suite の op が評価の履歴へ自動で追記されることの試験。model_dir の有無による追記と、戻り値のキーの不変を確かめる。
# {"責務":{"BenchmarkSuiteAutoAppendTest":"trainer の benchmark_suite op が benchhistory_ops.suite_with_history を経由し、仕様どおりに履歴を残すことを確かめる"},
#  "処理":["一時フォルダにモデルのフォルダと固定の文章を作る","model_dir 付きで op を呼び、履歴が1行増えることを見る","model_dir 無しで op を呼び、履歴を作らないことを見る","戻り値のキーが従来の評価の結果と同じことを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import benchhistory_ops as ops  # noqa: E402
import trainer  # noqa: E402

CTX = 32
CFG = {"format": "open-llm-learner.language-model", "arch": "transformer", "d_model": 16, "n_layer": 1,
       "n_head": 2, "context": CTX, "vocab_size": 256, "vocab_merges": 0, "pre_tokenizer": "none",
       "tokenizer": "bytes"}
TEXT = "自動追記の試験に使う固定の文章です。同じ成果物は同じ値を返します。 " * 6


class BenchmarkSuiteAutoAppendTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダにバイトの成果物（モデルのフォルダ）と固定の文章を作り、評価の入力を用意する"}}
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name)
        self.model_dir = root / "model"
        self.model_dir.mkdir()
        torch.manual_seed(0)
        torch.save(trainer.make_model(dict(CFG)).state_dict(), self.model_dir / "model.pt")
        (self.model_dir / "config.json").write_text(json.dumps(CFG), encoding="utf-8")
        self.text = root / "fixed.txt"
        self.text.write_text(TEXT, encoding="utf-8")
        self.base = {"model_dir": str(self.model_dir), "dataset": str(self.text),
                     "prompts": ["自動", "同じ"], "max_new_tokens": 4,
                     "thresholds": {"max_perplexity": 1e9}}
        self.history = self.model_dir / "bench_history.jsonl"

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_op_with_model_dir_appends_one_line(self):
        # {"責務":{"test_op_with_model_dir_appends_one_line":"model_dir 付きの op で履歴が1行増え、history_path が返ることを確かめる"}}
        out = trainer.benchmark_suite_op(dict(self.base))
        self.assertTrue(self.history.exists())
        self.assertEqual(len(ops.history_read_op({"model_dir": str(self.model_dir)})["records"]), 1)
        self.assertEqual(out["history_path"], str(self.history))

    def test_op_without_model_dir_writes_no_history(self):
        # {"責務":{"test_op_without_model_dir_writes_no_history":"model_dir が無い時は履歴ファイルを作らず、history_path も付けないことを確かめる"}}
        fake = {"pass": False, "checks": [], "bench": {}, "agreement": {}}
        req = {"dataset": self.base["dataset"]}
        with mock.patch.object(ops.benchsuite, "benchmark_suite", return_value=fake):
            out = trainer.benchmark_suite_op(req)
        self.assertEqual(out, fake)
        self.assertNotIn("history_path", out)
        self.assertFalse(self.history.exists())

    def test_op_keeps_existing_return_keys(self):
        # {"責務":{"test_op_keeps_existing_return_keys":"op の戻り値のキーが benchsuite の結果のキーに history_path を足したものだけであることを確かめる"}}
        plain = ops.benchsuite.benchmark_suite(dict(self.base))
        out = trainer.benchmark_suite_op(dict(self.base))
        self.assertEqual(set(out.keys()) - {"history_path"}, set(plain.keys()))
        self.assertEqual(out["pass"], plain["pass"])


if __name__ == "__main__":
    unittest.main()
