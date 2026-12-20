#!/usr/bin/env python3
# RWKV 風の言語モデル（arch "rwkv"。AR03）の試験。小さな偽のデータで、形・保存と読み込み・1 ステップの学習・長さに依らない形を実際に動かす。
# {"責務":{"RWKVArchTest":"前向きの形、保存と読み込みで出力が一致すること、小設定の学習の 1 ステップが有限の損失を返すこと、系列の長さに依らない形を確かめる"},
#  "処理":["モデルを直接作って形を調べる","一時フォルダで学習し、保存した重みを読み直して出力を比べる","1 ステップの学習の損失を調べる","長さの違う系列で形と因果性を調べる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rwkv_arch  # noqa: E402
import trainer  # noqa: E402

TEXT = ("the quick brown fox jumps over the lazy dog. " * 40)


# {"責務":{"RWKVArchTest":"rwkv の形・保存と読込・1 ステップの損失・長さに依らない形を試験する"}}
class RWKVArchTest(unittest.TestCase):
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
        # {"責務":{"_req":"小さな rwkv の学習要求を作る"},"引数":{"out":"出力先の名前","kw":"上書き"},"戻り値":{"req":"要求"}}
        req = {"dataset": str(self.root / "data"), "out_dir": str(self.root / out), "arch": "rwkv", "d_model": 16, "n_layer": 2,
               "n_head": 2, "context": 16, "steps": 2, "batch_size": 4, "log_every": 1, "skip_hardware_check": True, "device": "cpu"}
        req.update(kw)
        return req

    def test_forward_shape_and_length_independence(self):
        # {"責務":{"test_forward_shape_and_length_independence":"出力の形が（batch, T, vocab）になり、学習時と違う長さの系列でも動く"}}
        torch.manual_seed(0)
        m = rwkv_arch.RWKVLM(16, 2, 2, 256).eval()
        with torch.no_grad():
            self.assertEqual(tuple(m(torch.randint(0, 256, (2, 7))).shape), (2, 7, 256))
            self.assertEqual(tuple(m(torch.randint(0, 256, (1, 40))).shape), (1, 40, 256))

    def test_causal_future_tokens_do_not_change_past(self):
        # {"責務":{"test_causal_future_tokens_do_not_change_past":"後ろの語彙を変えても、前の位置の出力は変わらない（線形の再帰状態も因果的）"}}
        torch.manual_seed(0)
        m = rwkv_arch.RWKVLM(16, 2, 2, 256).eval()
        a = torch.randint(0, 256, (1, 12))
        b = a.clone()
        b[0, 7:] = (b[0, 7:] + 1) % 256
        with torch.no_grad():
            self.assertTrue(torch.allclose(m(a)[:, :7], m(b)[:, :7], atol=1e-5))
            self.assertFalse(torch.allclose(m(a)[:, 7:], m(b)[:, 7:], atol=1e-5))

    def test_save_and_load_give_same_output(self):
        # {"責務":{"test_save_and_load_give_same_output":"学習して保存した重みを読み直すと、同じ入力で出力が一致する。arch は config.json に残る"}}
        trainer.train(self._req("out"))
        out = self.root / "out"
        cfgj = json.loads((out / "config.json").read_text(encoding="utf-8"))
        self.assertEqual(cfgj["arch"], "rwkv")
        loaded, _, _ = trainer.load_model(str(out), "cpu")
        self.assertEqual(type(loaded).__name__, "RWKVLM")
        fresh = trainer.make_model(trainer.settings(self._req("out")))
        fresh.load_state_dict(torch.load(out / "model.pt", weights_only=True))
        x = torch.randint(0, 256, (2, 9))
        with torch.no_grad():
            self.assertTrue(torch.allclose(loaded.eval()(x), fresh.eval()(x), atol=1e-6))

    def test_one_train_step_returns_finite_loss(self):
        # {"責務":{"test_one_train_step_returns_finite_loss":"小設定の学習を 1 ステップ回すと、有限の損失が返る"}}
        res = trainer.train(self._req("one", steps=1))
        self.assertEqual(res["arch"], "rwkv")
        self.assertTrue(math.isfinite(res["final_train_loss"]))

    def test_output_is_finite_for_long_sequence(self):
        # {"責務":{"test_output_is_finite_for_long_sequence":"長い系列でも出力が有限で、形が系列の長さに従う（長さに依らない形）"}}
        torch.manual_seed(0)
        m = rwkv_arch.RWKVLM(16, 2, 2, 256).eval()
        with torch.no_grad():
            for length in (1, 5, 64):
                y = m(torch.randint(0, 256, (1, length)))
                self.assertEqual(tuple(y.shape), (1, length, 256))
                self.assertTrue(torch.isfinite(y).all().item())


if __name__ == "__main__":
    unittest.main()
