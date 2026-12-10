#!/usr/bin/env python3
# 評価の履歴の操作（benchhistory_ops）の試験。追記と読み戻しの往復、要求の拒否、評価と履歴の一体化を確かめる。
# {"責務":{"BenchHistoryOpsTest":"履歴の操作の入口が仕様どおりに動き、誤りを拒否することを確かめる"},
#  "処理":["一時フォルダにモデルのフォルダと固定の文章を作る","追記と読み戻しの往復・件数の範囲を見る","要求の誤りを拒否することを見る","評価と履歴を一緒に動かして行数を見る"],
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
TEXT = "履歴の操作の試験に使う固定の文章です。同じ成果物は同じ値を返します。 " * 6
REC = {"label": "first", "pass": True, "perplexity": 3.5, "reproducible_rate": 1.0, "dataset_sha256": "ab"}


class BenchHistoryOpsTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダにバイトの成果物（モデルのフォルダ）と固定の文章を作る"}}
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
                     "prompts": ["履歴", "同じ"], "max_new_tokens": 4}

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_append_then_read_round_trip(self):
        # {"責務":{"test_append_then_read_round_trip":"追記した要点が読み戻しで同じ項目・順序で返ることを確かめる"}}
        out = ops.history_append_op({"model_dir": str(self.model_dir), "record": REC})
        self.assertTrue(out["path"].endswith("bench_history.jsonl"))
        self.assertEqual(out["lines"], 1)
        ops.history_append_op({"model_dir": str(self.model_dir), "record": dict(REC, label="second")})
        got = ops.history_read_op({"model_dir": str(self.model_dir)})["records"]
        self.assertEqual([r["label"] for r in got], ["first", "second"])
        self.assertEqual(got[0], REC)

    def test_read_rejects_bad_limit(self):
        # {"責務":{"test_read_rejects_bad_limit":"limit の 0・1001・整数でない値を InputError で拒否することを確かめる"}}
        for limit in [0, 1001, "5", 2.0, True]:
            with self.subTest(limit=limit):
                with self.assertRaises(trainer.InputError):
                    ops.history_read_op({"model_dir": str(self.model_dir), "limit": limit})

    def test_append_rejects_missing_record_and_missing_dir(self):
        # {"責務":{"test_append_rejects_missing_record_and_missing_dir":"record の欠落と実在しない model_dir を InputError で拒否することを確かめる"}}
        with self.assertRaises(trainer.InputError):
            ops.history_append_op({"model_dir": str(self.model_dir)})
        with self.assertRaises(trainer.InputError):
            ops.history_append_op({"model_dir": str(self.model_dir / "none"), "record": REC})

    def test_suite_with_model_dir_writes_one_line(self):
        # {"責務":{"test_suite_with_model_dir_writes_one_line":"model_dir 付きでは履歴が1行増え、合否は評価の結果と同じになることを確かめる"}}
        req = dict(self.base, thresholds={"max_perplexity": 1e9})
        expected = ops.benchsuite.benchmark_suite(req)["pass"]
        out = ops.suite_with_history(req)
        self.assertEqual(out["pass"], expected)
        self.assertIn("history_path", out)
        self.assertEqual(len(ops.history_read_op({"model_dir": str(self.model_dir)})["records"]), 1)

    def test_suite_without_model_dir_writes_nothing(self):
        # {"責務":{"test_suite_without_model_dir_writes_nothing":"model_dir が無ければ履歴を書かず、結果に history_path も付けないことを確かめる"}}
        # 評価そのものは model_dir が要るので、評価の結果だけを偽物に差し替えて見る。
        fake = {"pass": False, "checks": [], "bench": {}, "agreement": {}}
        req = {"dataset": self.base["dataset"]}
        with mock.patch.object(ops.benchsuite, "benchmark_suite", return_value=fake):
            out = ops.suite_with_history(req)
        self.assertEqual(out, fake)
        self.assertNotIn("history_path", out)
        self.assertFalse((self.model_dir / "bench_history.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
