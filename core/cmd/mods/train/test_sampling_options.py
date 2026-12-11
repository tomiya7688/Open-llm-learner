#!/usr/bin/env python3
# 生成のサンプリング（top_k・top_p・repetition_penalty。U458）の試験。
# {"責務":{"module":"既定が従来と同じ出力になること、各オプションの効き、範囲外の拒否、同じ seed の再現を確かめる"},
#  "処理":["小さな Transformer と n-gram を一時フォルダで作る","従来の選び方を試験の中に写した基準と既定の出力を比べる","top_k=1 が温度 0 と一致すること・罰則・top_p の絞りを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダだけを書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path

import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ngram  # noqa: E402
import trainer  # noqa: E402

TEXT = "the cat sat on the mat. the dog sat on the log. " * 30


# {"責務":{"reference_sample":"従来の選び方（絞りなし）を、全履歴の再計算で写した基準","引数":{"model":"モデル","ids":"履歴","n":"個数","temperature":"温度","seed":"種"},"戻り値":"選んだ値のリスト"}}
def reference_sample(model, ids, ctx, n, temperature, seed):
    gen = torch.Generator().manual_seed(seed)
    local, out = list(ids), []
    with torch.no_grad():
        for _ in range(n):
            logits = model(torch.tensor([local[-ctx:]], dtype=torch.long))[0, -1].float()
            if temperature == 0:
                nxt = int(torch.argmax(logits).item())
            else:
                nxt = int(torch.multinomial(F.softmax(logits / temperature, dim=-1), 1, generator=gen).item())
            local.append(nxt)
            out.append(nxt)
    return out


class TorchSamplingTest(unittest.TestCase):
    # {"責務":{"TorchSamplingTest":"trainer の生成のサンプリング"},"副作用":{"ファイル":"一時フォルダ"}}
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        Path(cls.tmp.name, "d.txt").write_text(TEXT, encoding="utf-8")
        cls.out = os.path.join(cls.tmp.name, "m")
        trainer.train({"dataset": os.path.join(cls.tmp.name, "d.txt"), "out_dir": cls.out, "arch": "transformer",
                       "d_model": 16, "n_layer": 1, "n_head": 2, "context": 16, "steps": 20, "batch_size": 4,
                       "lr": 0.01, "device": "cpu"})
        cls.model, cls.cfg, cls.merges = trainer.load_model(cls.out, torch.device("cpu"))
        cls.ids = list("the cat".encode("utf-8"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def sample(self, temperature=0.8, seed=3, n=20, **kw):
        # {"責務":{"sample":"_sample_ids を指定の絞りで走らせる"},"戻り値":"選んだ値のリスト"}
        gen = torch.Generator().manual_seed(seed)
        return list(trainer._sample_ids(self.model, self.ids, 16, n, temperature, gen, torch.device("cpu"), **kw))

    def test_defaults_match_previous_output(self):
        for t in (0, 0.8):
            ref = reference_sample(self.model, self.ids, 16, 20, t, 3)
            self.assertEqual(self.sample(temperature=t), ref)
            self.assertEqual(self.sample(temperature=t, top_k=0, top_p=1.0, repetition_penalty=1.0), ref)

    def test_same_seed_reproduces(self):
        kw = dict(top_k=5, top_p=0.9, repetition_penalty=1.2)
        self.assertEqual(self.sample(**kw), self.sample(**kw))

    def test_top_k_one_equals_temperature_zero(self):
        self.assertEqual(self.sample(temperature=0.8, top_k=1), self.sample(temperature=0))

    def test_tiny_top_p_equals_greedy(self):
        self.assertEqual(self.sample(temperature=0.8, top_p=1e-6), self.sample(temperature=0))

    def test_filter_logits(self):
        logits = torch.tensor([3.0, 2.0, 1.0, -1.0])
        k2 = trainer._filter_logits(logits, [], 2, 1.0, 1.0)
        self.assertTrue(torch.isinf(k2[2]) and torch.isinf(k2[3]) and k2[0] == 3.0)
        pen = trainer._filter_logits(logits, [0, 3], 0, 1.0, 2.0)
        self.assertEqual(pen.tolist(), [1.5, 2.0, 1.0, -2.0])
        self.assertEqual(logits.tolist(), [3.0, 2.0, 1.0, -1.0])  # 元は書き換えない
        p = trainer._filter_logits(logits, [], 0, 0.5, 1.0)
        self.assertEqual(torch.isfinite(p).sum().item(), 1)  # 最上位だけ残る

    def test_penalty_changes_greedy_output(self):
        base = self.sample(temperature=0, n=30)
        pen = self.sample(temperature=0, n=30, repetition_penalty=5.0)
        self.assertNotEqual(base, pen)

    def test_rejects_out_of_range(self):
        for bad in ({"top_k": -1}, {"top_k": 1.5}, {"top_k": True}, {"top_p": 0}, {"top_p": 1.1},
                    {"top_p": float("nan")}, {"repetition_penalty": 0}, {"repetition_penalty": 11},
                    {"repetition_penalty": "1"}):
            with self.assertRaises(trainer.InputError, msg=str(bad)):
                trainer.sampling_options(bad)
            with self.assertRaises(trainer.InputError, msg=str(bad)):
                trainer.generate(dict(bad, model_dir=self.out, prompt="the", max_new_tokens=2, device="cpu"))
        self.assertEqual(trainer.sampling_options({}), (0, 1.0, 1.0))

    def test_generate_accepts_options(self):
        req = {"model_dir": self.out, "prompt": "the cat", "max_new_tokens": 8, "seed": 1, "device": "cpu"}
        a = trainer.generate(dict(req, top_k=1))
        b = trainer.generate(dict(req, temperature=0))
        self.assertEqual(a["text"], b["text"])


class NgramSamplingTest(unittest.TestCase):
    # {"責務":{"NgramSamplingTest":"n-gram の生成のサンプリング"}}
    def setUp(self):
        self.table = ngram.train_counts(TEXT.encode("utf-8"), 3)
        self.prompt = b"the c"

    def run_gen(self, **kw):
        return ngram.generate(self.table, self.prompt, 3, 0.1, 40, 7, **kw)

    def test_defaults_match_previous_output(self):
        # 従来の選び方（rng.choices を直接）を写した基準と一致する
        import random
        rng, hist, ref = random.Random(7), list(self.prompt), []
        for _ in range(40):
            ctx = tuple(hist[-2:])
            w = [ngram.next_prob(self.table, ctx, v, 0.1) for v in range(ngram.VOCAB)]
            nxt = rng.choices(range(ngram.VOCAB), weights=w, k=1)[0]
            hist.append(nxt)
            ref.append(nxt)
        self.assertEqual(self.run_gen(), ref)
        self.assertEqual(self.run_gen(top_k=0, top_p=1.0, repetition_penalty=1.0), ref)
        self.assertEqual(list(ngram.generate_iter(self.table, self.prompt, 3, 0.1, 40, 7)), ref)

    def test_top_k_one_is_greedy_and_seed_free(self):
        a = ngram.generate(self.table, self.prompt, 3, 0.1, 30, 1, top_k=1)
        b = ngram.generate(self.table, self.prompt, 3, 0.1, 30, 99, top_k=1)
        self.assertEqual(a, b)
        self.assertEqual(self.run_gen(top_p=1e-9), self.run_gen(top_k=1))

    def test_same_seed_reproduces_and_iter_matches(self):
        kw = dict(top_k=4, top_p=0.9, repetition_penalty=1.5)
        self.assertEqual(self.run_gen(**kw), self.run_gen(**kw))
        self.assertEqual(list(ngram.generate_iter(self.table, self.prompt, 3, 0.1, 40, 7, **kw)), self.run_gen(**kw))

    def test_shape_weights(self):
        w = [0.0] * ngram.VOCAB
        w[65], w[66], w[67] = 0.5, 0.3, 0.2
        self.assertEqual(sum(1 for x in ngram._shape_weights(w, [], 2, 1.0, 1.0) if x > 0), 2)
        out = ngram._shape_weights(w, [65], 0, 1.0, 2.0)
        self.assertAlmostEqual(out[65], 0.25)
        self.assertEqual(sum(1 for x in ngram._shape_weights(w, [], 0, 0.6, 1.0) if x > 0), 2)

    def test_rejects_out_of_range(self):
        for bad in ({"top_k": -1}, {"top_k": 1.0}, {"top_p": 0}, {"top_p": 2}, {"repetition_penalty": 0},
                    {"repetition_penalty": 99}, {"top_p": float("inf")}, {"top_k": True}):
            with self.assertRaises(ValueError, msg=str(bad)):
                ngram.generate(self.table, self.prompt, 3, 0.1, 3, 0, **bad)

    def test_op_passes_options(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "d.txt").write_text(TEXT, encoding="utf-8")
            ngram.ngram_train({"dataset": os.path.join(d, "d.txt"), "out_dir": os.path.join(d, "m"), "order": 3})
            req = {"model_dir": os.path.join(d, "m"), "prompt": "the c", "max_new_tokens": 20}
            r1 = ngram.ngram_generate(dict(req, seed=1, top_k=1))
            r2 = ngram.ngram_generate(dict(req, seed=2, top_k=1))
            self.assertEqual(r1["text"], r2["text"])
            with self.assertRaises(ValueError):
                ngram.ngram_generate(dict(req, top_p=0))


if __name__ == "__main__":
    unittest.main()
