#!/usr/bin/env python3
# RWKV-7 風の言語モデル（rwkv7_arch）の試験。小さな設定で、形・因果性・1 ステップの学習・保存と読込・生成の長さを実際に動かして確かめる。
# {"責務":{"RWKV7ArchTest":"形と因果性、1 ステップの学習で重みが動くこと、保存と読込で出力が一致すること、生成の長さを試験する"},
#  "処理":["モデルを直接作って形と因果性を調べる","1 ステップの勾配降下で重みが動き、損失が有限であることを調べる","重みを一時フォルダに保存し、読み直して出力を比べる","生成の長さと不正な引数を調べる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import math
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rwkv7_arch  # noqa: E402

D, LAYERS, HEADS, VOCAB = 16, 2, 2, 256


# {"責務":{"RWKV7ArchTest":"rwkv7 の形・因果性・学習の 1 ステップ・保存と読込・生成を試験する"}}
class RWKV7ArchTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"乱数の種を固定し、小さなモデルを作る"}}
        torch.manual_seed(0)
        self.model = rwkv7_arch.RWKV7LM(D, LAYERS, HEADS, VOCAB)

    def test_forward_shape_and_length_independence(self):
        # {"責務":{"test_forward_shape_and_length_independence":"出力の形が（batch, T, vocab）になり、長さの違う系列でも動く"}}
        self.model.eval()
        with torch.no_grad():
            self.assertEqual(tuple(self.model(torch.randint(0, VOCAB, (2, 7))).shape), (2, 7, VOCAB))
            self.assertEqual(tuple(self.model(torch.randint(0, VOCAB, (1, 40))).shape), (1, 40, VOCAB))
            for length in (1, 5, 33):
                y = self.model(torch.randint(0, VOCAB, (1, length)))
                self.assertTrue(torch.isfinite(y).all().item())

    def test_causal_future_tokens_do_not_change_past(self):
        # {"責務":{"test_causal_future_tokens_do_not_change_past":"後ろの語彙を変えても、前の位置の出力は変わらない（状態の更新も因果的）"}}
        self.model.eval()
        a = torch.randint(0, VOCAB, (1, 12))
        b = a.clone()
        b[0, 7:] = (b[0, 7:] + 1) % VOCAB
        with torch.no_grad():
            self.assertTrue(torch.allclose(self.model(a)[:, :7], self.model(b)[:, :7], atol=1e-5))
            self.assertFalse(torch.allclose(self.model(a)[:, 7:], self.model(b)[:, 7:], atol=1e-5))

    def test_one_train_step_moves_weights_and_loss_is_finite(self):
        # {"責務":{"test_one_train_step_moves_weights_and_loss_is_finite":"1 ステップの勾配降下で重みが動き、その前の損失が有限である"}}
        self.model.train()
        before = {name: p.detach().clone() for name, p in self.model.named_parameters()}
        opt = torch.optim.SGD(self.model.parameters(), lr=0.1)
        x = torch.randint(0, VOCAB, (2, 10))
        y = torch.randint(0, VOCAB, (2, 10))
        logits = self.model(x)
        loss = torch.nn.functional.cross_entropy(logits.reshape(-1, VOCAB), y.reshape(-1))
        self.assertTrue(math.isfinite(loss.item()))
        loss.backward()
        opt.step()
        moved = [name for name, p in self.model.named_parameters() if not torch.equal(before[name], p.detach())]
        self.assertTrue(any(n.startswith("blocks.0.time.") for n in moved))
        self.assertIn("head.weight", moved)

    def test_save_and_load_give_same_output(self):
        # {"責務":{"test_save_and_load_give_same_output":"重みを保存して読み直すと、同じ入力で出力が一致する"}}
        self.model.eval()
        x = torch.randint(0, VOCAB, (2, 9))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "model.pt"
            torch.save(self.model.state_dict(), path)
            fresh = rwkv7_arch.RWKV7LM(D, LAYERS, HEADS, VOCAB)
            fresh.load_state_dict(torch.load(path, weights_only=True))
        fresh.eval()
        with torch.no_grad():
            self.assertTrue(torch.allclose(self.model(x), fresh(x), atol=1e-6))

    def test_generate_length(self):
        # {"責務":{"test_generate_length":"生成は与えた長さの後ろに n_new 個を足し、n_new が 0 なら変えない、負なら ValueError"}}
        self.model.eval()
        ids = torch.randint(0, VOCAB, (2, 5))
        out = self.model.generate(ids, 6)
        self.assertEqual(tuple(out.shape), (2, 11))
        self.assertTrue(torch.equal(out[:, :5], ids))
        self.assertTrue(torch.equal(self.model.generate(ids, 0), ids))
        with self.assertRaises(ValueError):
            self.model.generate(ids, -1)

    def test_invalid_arguments_raise(self):
        # {"責務":{"test_invalid_arguments_raise":"d が n_head で割り切れない時と、layers が 0 の時に ValueError になる"}}
        with self.assertRaises(ValueError):
            rwkv7_arch.RWKV7LM(15, 1, 2, VOCAB)
        with self.assertRaises(ValueError):
            rwkv7_arch.RWKV7LM(16, 0, 2, VOCAB)


if __name__ == "__main__":
    unittest.main()
