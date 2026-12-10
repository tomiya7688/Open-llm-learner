#!/usr/bin/env python3
# 評価のまとめ実行（benchsuite）の試験。閾値の検査、合否の決まり方、期待の無い時の拒否を確かめる。
# {"責務":{"BenchSuiteTest":"閾値の型と範囲の検査、合否が閾値で決まること、期待の一致率の閾値に期待が要ることを確かめる"},
#  "処理":["バイトの成果物と固定の文章を作る","閾値の誤りを拒否することを見る","閾値を緩く・厳しくして合否が変わることを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import benchsuite  # noqa: E402
import trainer  # noqa: E402

CTX = 32
CFG = {"format": "open-llm-learner.language-model", "arch": "transformer", "d_model": 16, "n_layer": 1,
       "n_head": 2, "context": CTX, "vocab_size": 256, "vocab_merges": 0, "pre_tokenizer": "none",
       "tokenizer": "bytes"}
TEXT = "評価のまとめ実行の試験に使う固定の文章です。同じ成果物は同じ値を返します。 " * 6


class BenchSuiteTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダにバイトの成果物・固定の文章・文頭を作る"}}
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
                     "prompts": ["評価", "同じ"], "max_new_tokens": 4}

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_bad_thresholds_are_refused(self):
        # {"責務":{"test_bad_thresholds_are_refused":"未知の項目・型の誤り・範囲外を拒否する"}}
        bad = [
            "x", {"max_perplexity": 0}, {"max_perplexity": True}, {"min_reproducible_rate": 1.5},
            {"min_reproducible_rate": -0.1}, {"unknown": 1}, {"min_expected_match_rate": float("nan")},
        ]
        for th in bad:
            with self.subTest(th=th):
                with self.assertRaises(trainer.InputError):
                    benchsuite.check_thresholds(th)

    def test_pass_follows_the_thresholds(self):
        # {"責務":{"test_pass_follows_the_thresholds":"再現率は常に 1（同じ成果物）、困惑度は閾値で合否が決まる"}}
        loose = benchsuite.benchmark_suite(dict(self.base, thresholds={"max_perplexity": 1e9}))
        self.assertTrue(loose["pass"])
        self.assertEqual([c["name"] for c in loose["checks"]], ["perplexity", "reproducible_rate"])
        tight = benchsuite.benchmark_suite(dict(self.base, thresholds={"max_perplexity": 1e-9}))
        self.assertFalse(tight["pass"])
        self.assertFalse(tight["checks"][0]["pass"])
        self.assertTrue(tight["checks"][1]["pass"])

    def test_expected_match_threshold_needs_expected(self):
        # {"責務":{"test_expected_match_threshold_needs_expected":"期待の一致率の閾値は、期待の続きが無いと拒否する"}}
        req = dict(self.base, thresholds={"min_expected_match_rate": 0.0})
        with self.assertRaises(trainer.InputError):
            benchsuite.benchmark_suite(req)
        ok = benchsuite.benchmark_suite(dict(req, expected=["x", "y"]))
        self.assertIn("expected_match_rate", [c["name"] for c in ok["checks"]])


if __name__ == "__main__":
    unittest.main()
