#!/usr/bin/env python3
# Titans 風の言語モデル（arch "titans"）の試験。小さな設定で、形・因果性・1 ステップの学習・保存と読込・生成の長さを実際に動かす。
# {"責務":{"TitansArchTest":"前向きの形と因果性、1 ステップの学習で重みが動くこと、保存と読込で出力が一致すること、生成の長さを確かめる"},
#  "処理":["モデルを直接作って形と因果性を調べる","1 ステップの学習の前後で重みを比べる","一時フォルダに保存し、読み直して出力を比べる","生成の長さを調べる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parent))
import titans_arch  # noqa: E402

VOCAB = 256
D = 16
LAYERS = 2
N_HEAD = 2
T = 20  # 塊（CHUNK = 8）が 3 つ以上に跨る長さ


# {"責務":{"TitansArchTest":"titans の形・因果性・1 ステップの学習・保存と読込・生成の長さを試験する"}}
class TitansArchTest(unittest.TestCase):
    # {"責務":{"_model":"試験用の小さな TitansLM を、乱数の種を決めて作る"},"引数":{"seed":"乱数の種"},"戻り値":{"model":"TitansLM"},"副作用":"乱数の状態を変える","エラー":"なし"}
    def _model(self, seed=0):
        torch.manual_seed(seed)
        return titans_arch.TitansLM(D, LAYERS, N_HEAD, VOCAB)

    # {"責務":{"test_forward_shape_and_length_independence":"出力の形が（batch, T, vocab）になり、学習時と違う長さの系列でも動く"}}
    def test_forward_shape_and_length_independence(self):
        m = self._model().eval()
        with torch.no_grad():
            self.assertEqual(tuple(m(torch.randint(0, VOCAB, (2, T))).shape), (2, T, VOCAB))
            self.assertEqual(tuple(m(torch.randint(0, VOCAB, (1, 3))).shape), (1, 3, VOCAB))
            self.assertEqual(tuple(m(torch.randint(0, VOCAB, (1, 41))).shape), (1, 41, VOCAB))

    # {"責務":{"test_causal_future_tokens_do_not_change_past":"後ろの語彙を変えても、前の位置の出力は変わらない（記憶の読み書きも因果的）"}}
    def test_causal_future_tokens_do_not_change_past(self):
        m = self._model().eval()
        a = torch.randint(0, VOCAB, (1, T))
        b = a.clone()
        cut = 10  # 二つ目の塊の途中から変える
        b[0, cut:] = (b[0, cut:] + 1) % VOCAB
        with torch.no_grad():
            ya, yb = m(a), m(b)
        self.assertTrue(torch.allclose(ya[:, :cut], yb[:, :cut], atol=1e-5))
        self.assertFalse(torch.allclose(ya[:, cut:], yb[:, cut:], atol=1e-5))

    # {"責務":{"test_one_train_step_moves_weights":"1 ステップの学習で損失が有限になり、本体と記憶の重みが動く"}}
    def test_one_train_step_moves_weights(self):
        m = self._model().train()
        opt = torch.optim.SGD(m.parameters(), lr=1e-2)
        x = torch.randint(0, VOCAB, (2, T))
        before = {n: p.detach().clone() for n, p in m.named_parameters()}
        logits = m(x)
        loss = F.cross_entropy(logits[:, :-1].reshape(-1, VOCAB), x[:, 1:].reshape(-1))
        self.assertTrue(torch.isfinite(loss).item())
        loss.backward()
        # 記憶の初期の重みにも勾配が届くこと（推論中の更新を通して学習できること）
        self.assertIsNotNone(m.blocks[0].mem.mem_w1.grad)
        self.assertGreater(m.blocks[0].mem.mem_w1.grad.abs().sum().item(), 0.0)
        opt.step()
        moved = [n for n, p in m.named_parameters() if not torch.equal(p.detach(), before[n])]
        self.assertIn("blocks.0.mem.mem_w1", moved)
        self.assertIn("head.weight", moved)

    # {"責務":{"test_memory_updates_at_inference":"推論中でも記憶の重みが塊ごとに変わる（同じ入力でも記憶の状態が進む）"}}
    def test_memory_updates_at_inference(self):
        m = self._model().eval()
        mem = m.blocks[0].mem
        state = mem.init_state(1)
        k = torch.randn(1, 8, D)
        v = torch.randn(1, 8, D)
        with torch.no_grad():
            new_state = mem.update(k, v, state)
        self.assertFalse(torch.allclose(new_state[0], state[0]))
        self.assertFalse(new_state[0].requires_grad)

    # {"責務":{"test_save_and_load_give_same_output":"保存した重みを新しいモデルに読み直すと、同じ入力で出力が一致する"}}
    def test_save_and_load_give_same_output(self):
        m = self._model(seed=1).eval()
        x = torch.randint(0, VOCAB, (2, 9))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "model.pt"
            torch.save(m.state_dict(), path)
            fresh = titans_arch.TitansLM(D, LAYERS, N_HEAD, VOCAB)
            fresh.load_state_dict(torch.load(path, weights_only=True))
        fresh.eval()
        with torch.no_grad():
            self.assertTrue(torch.allclose(m(x), fresh(x), atol=1e-6))

    # {"責務":{"test_generate_length":"生成は入力の列の後ろに指定した数の語を足し、入力の前半は変えない"}}
    def test_generate_length(self):
        m = self._model().eval()
        ids = [1, 2, 3]
        out = m.generate(ids, 5)
        self.assertEqual(len(out), len(ids) + 5)
        self.assertEqual(out[:3], ids)
        self.assertTrue(all(0 <= i < VOCAB for i in out))
        self.assertEqual(m.generate(ids, 0), ids)
        self.assertTrue(m.training is False)

    # {"責務":{"test_invalid_arguments_raise":"不正な引数は ValueError になる"}}
    def test_invalid_arguments_raise(self):
        with self.assertRaises(ValueError):
            titans_arch.TitansLM(D, 0, N_HEAD, VOCAB)
        with self.assertRaises(ValueError):
            titans_arch.TitansLM(D, LAYERS, 3, VOCAB)
        m = self._model()
        with self.assertRaises(ValueError):
            m.generate([], 2)
        with self.assertRaises(ValueError):
            m.generate([1], -1)


if __name__ == "__main__":
    unittest.main()
