#!/usr/bin/env python3
# Hybrid 言語モデル（arch "hybrid"：線形状態と注意の交互。U463）の試験。小さな偽のデータで、学習・生成・保存・再開を実際に動かす。
# {"責務":{"HybridArchTest":"構造の交互、因果性、設定の検査、学習・生成・保存・再開（arch_signature）、既存 arch の署名が変わらないことを確かめる"},
#  "処理":["モデルを直接作って形と因果性を調べる","一時フォルダで学習し、生成・再開する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

TEXT = ("the quick brown fox jumps over the lazy dog. " * 40)


class HybridArchTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダと学習データを作る"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "data").mkdir()
        (self.root / "data" / "a.txt").write_text(TEXT, encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def _req(self, out, **kw):
        # {"責務":{"_req":"小さな hybrid の学習要求を作る"},"引数":{"out":"出力先の名前","kw":"上書き"},"戻り値":{"req":"要求"}}
        req = {"dataset": str(self.root / "data"), "out_dir": str(self.root / out), "arch": "hybrid", "d_model": 16, "n_layer": 3,
               "n_head": 2, "context": 16, "steps": 4, "batch_size": 4, "log_every": 2, "skip_hardware_check": True, "device": "cpu"}
        req.update(kw)
        return req

    def test_layers_alternate_state_and_attention(self):
        # {"責務":{"test_layers_alternate_state_and_attention":"偶数番目が線形状態、奇数番目が注意で、出力の形が（batch, T, vocab）になる"}}
        m = trainer.make_model(trainer.settings(self._req("o")))
        kinds = [type(b).__name__ for b in m.blocks]
        self.assertEqual(kinds, ["StateBlock", "LlamaBlock", "StateBlock"])
        self.assertEqual(tuple(m(torch.randint(0, 256, (2, 7))).shape), (2, 7, 256))

    def test_causal_future_tokens_do_not_change_past(self):
        # {"責務":{"test_causal_future_tokens_do_not_change_past":"後ろの語彙を変えても、前の位置の出力は変わらない（因果的）"}}
        torch.manual_seed(0)
        m = trainer.make_model(trainer.settings(self._req("o"))).eval()
        a = torch.randint(0, 256, (1, 8))
        b = a.clone()
        b[0, 5:] = (b[0, 5:] + 1) % 256
        with torch.no_grad():
            self.assertTrue(torch.allclose(m(a)[:, :5], m(b)[:, :5], atol=1e-6))
            self.assertFalse(torch.allclose(m(a)[:, 5:], m(b)[:, 5:], atol=1e-6))

    def test_gqa_applies_to_attention_layers(self):
        # {"責務":{"test_gqa_applies_to_attention_layers":"n_kv_head は hybrid の注意の層にも効く。割り切れない値は拒否する"}}
        cfg = trainer.settings(self._req("o", n_kv_head=1))
        m = trainer.make_model(cfg)
        self.assertEqual(m.blocks[1].kv_heads, 1)
        for bad in (3, 0):
            with self.assertRaises(trainer.InputError):
                trainer.settings(self._req("o", n_kv_head=bad))
        with self.assertRaises(trainer.InputError):
            trainer.settings(self._req("o", arch="transformer", n_kv_head=1))

    def test_settings_checks(self):
        # {"責務":{"test_settings_checks":"d_model が頭で割れない・頭の次元が奇数・lora_target all・知らない arch を拒否する"}}
        for kw in ({"d_model": 15}, {"d_model": 18, "n_head": 6}, {"lora_target": "all", "lora_rank": 2}, {"arch": "hybrid2"}):
            with self.subTest(kw=kw), self.assertRaises(trainer.InputError):
                trainer.settings(self._req("o", **kw))

    def test_train_generate_and_save(self):
        # {"責務":{"test_train_generate_and_save":"学習して成果物を保存し、読み直して生成できる。arch は config.json に残る"}}
        res = trainer.train(self._req("out"))
        self.assertEqual(res["arch"], "hybrid")
        out = self.root / "out"
        cfgj = json.loads((out / "config.json").read_text(encoding="utf-8"))
        self.assertEqual(cfgj["arch"], "hybrid")
        model, _, _ = trainer.load_model(str(out), "cpu")
        self.assertEqual(type(model).__name__, "HybridLM")
        gen = trainer.generate({"model_dir": str(out), "prompt": "the ", "max_new_tokens": 5, "seed": 1, "device": "cpu"})
        self.assertEqual(len(gen["text"]) >= 1, True)

    def test_resume_matches_and_signature_guards(self):
        # {"責務":{"test_resume_matches_and_signature_guards":"途中の保存から再開できる。構造が違うと拒否する。arch_signature に hybrid が入る"}}
        trainer.train(self._req("p", steps=4, checkpoint_every=2, seed=3))
        res = trainer.train(self._req("p", steps=6, checkpoint_every=2, seed=3, resume=True))
        self.assertEqual(res["steps"], 6)
        self.assertFalse(res["paused"])
        trainer.train(self._req("q", steps=6, checkpoint_every=2, seed=3))  # 中断なしの学習と、重みが一致する
        a = torch.load(self.root / "p" / "model.pt", weights_only=True)
        b = torch.load(self.root / "q" / "model.pt", weights_only=True)
        for k in a:
            self.assertTrue(torch.allclose(a[k], b[k], atol=1e-6), k)
        cfg = trainer.settings(self._req("p"))
        self.assertEqual(trainer.arch_signature(cfg, 10)["arch"], "hybrid")
        with self.assertRaises(trainer.InputError):
            trainer.train(self._req("p", steps=6, n_layer=2, resume=True, seed=3))

    def test_existing_arch_signature_unchanged(self):
        # {"責務":{"test_existing_arch_signature_unchanged":"transformer の署名に、hybrid のために足した項目が入らない"}}
        sig = trainer.arch_signature(trainer.settings(self._req("o", arch="transformer")), 10)
        self.assertNotIn("n_kv_head", sig)
        self.assertEqual(sig["arch"], "transformer")


if __name__ == "__main__":
    unittest.main()
