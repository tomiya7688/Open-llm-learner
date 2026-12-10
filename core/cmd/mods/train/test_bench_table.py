#!/usr/bin/env python3
# 評価の固定表（U315）を確かめる試験。同じ成果物と同じ文章で同じ値が出ること、文章の sha256 が文章と一致すること、
# 短すぎる文章を拒否すること。
# {"責務":{"BenchTableTest":"固定表の値が再現すること、困惑度が損失の指数になること、文章の sha256 が合うこと、短い文章を拒否すること。生成の再現率と一致率（GenerationAgreementTest）を含む"},
#  "処理":["バイトの語彙の成果物と固定の文章を作る","二回測って同じ値になることを見る","困惑度と sha256 を確かめる","短い文章を拒否されることを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import hashlib
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import benchtable  # noqa: E402
import trainer  # noqa: E402

CTX = 32
CFG = {"format": "open-llm-learner.language-model", "arch": "transformer", "d_model": 16, "n_layer": 1,
       "n_head": 2, "context": CTX, "vocab_size": 256, "vocab_merges": 0, "pre_tokenizer": "none",
       "tokenizer": "bytes"}
TEXT = ("これは評価の固定表の試験に使う文章です。同じ文章なら、同じ成果物から同じ値が出るはずです。 "
        "The quick brown fox jumps over the lazy dog. " * 4)


class BenchTableTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダにバイトの成果物と固定の文章を作る"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.model_dir = self.root / "model"
        self.model_dir.mkdir()
        torch.manual_seed(0)
        torch.save(trainer.make_model(dict(CFG)).state_dict(), self.model_dir / "model.pt")
        (self.model_dir / "config.json").write_text(json.dumps(CFG), encoding="utf-8")
        self.text = self.root / "fixed.txt"
        self.text.write_text(TEXT, encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_same_artifact_and_text_give_the_same_value(self):
        # {"責務":{"test_same_artifact_and_text_give_the_same_value":"二回測って損失・困惑度・文字数が同じになる"}}
        req = {"model_dir": str(self.model_dir), "dataset": str(self.text), "device": "cpu"}
        first = benchtable.bench_table(dict(req))
        second = benchtable.bench_table(dict(req))
        self.assertEqual(first, second)

    def test_perplexity_is_exp_of_loss_and_hash_matches(self):
        # {"責務":{"test_perplexity_is_exp_of_loss_and_hash_matches":"困惑度が損失の指数で、sha256 が文章のバイト列と一致する"}}
        res = benchtable.bench_table({"model_dir": str(self.model_dir), "dataset": str(self.text), "device": "cpu"})
        self.assertAlmostEqual(res["perplexity"], math.exp(res["loss"]), places=6)
        self.assertEqual(res["dataset_sha256"], hashlib.sha256(TEXT.encode("utf-8")).hexdigest())
        self.assertGreater(res["count"], 0)

    def test_too_short_text_is_refused(self):
        # {"責務":{"test_too_short_text_is_refused":"文脈より短い文章は入力の誤りとして拒否する"}}
        short = self.root / "short.txt"
        short.write_text("abc", encoding="utf-8")
        with self.assertRaises(trainer.InputError):
            benchtable.bench_table({"model_dir": str(self.model_dir), "dataset": str(short), "device": "cpu"})


class GenerationAgreementTest(BenchTableTest):
    def test_reproducibility_and_expected_match(self):
        # {"責務":{"test_reproducibility_and_expected_match":"温度 0 の続きは毎回同じで再現率は 1、期待の続きとの一致率は期待の値で決まる"}}
        req = {"model_dir": str(self.model_dir), "prompts": ["abc", "xyz"], "max_new_tokens": 4, "device": "cpu"}
        res = benchtable.generation_agreement(dict(req))
        self.assertEqual(res["cases"], 2)
        self.assertEqual(res["reproducible_rate"], 1.0)
        self.assertNotIn("expected_match_rate", res)
        # 期待の続きは、実際の続きと一致させたものと、ずらしたものを一つずつ用意する
        first = trainer.generate({"model_dir": str(self.model_dir), "prompt": "abc", "max_new_tokens": 4,
                                  "temperature": 0, "device": "cpu"})["continuation"]
        res2 = benchtable.generation_agreement(dict(req, expected=[first, first + "!"]))
        self.assertEqual(res2["expected_match_rate"], 0.5)

    def test_bad_inputs_are_refused(self):
        # {"責務":{"test_bad_inputs_are_refused":"空の文頭の一覧・期待の件数の違いを拒否する"}}
        for bad in ([], [""], "abc"):
            with self.assertRaises(trainer.InputError):
                benchtable.generation_agreement({"model_dir": str(self.model_dir), "prompts": bad, "device": "cpu"})
        with self.assertRaises(trainer.InputError):
            benchtable.generation_agreement({"model_dir": str(self.model_dir), "prompts": ["a", "b"],
                                             "expected": ["x"], "device": "cpu"})


if __name__ == "__main__":
    unittest.main()
