#!/usr/bin/env python3
# TTT 風の言語モデル（arch "ttt"）の試験。小さな設定で、形・因果性・1 ステップの学習・保存と読み込み・生成の長さを実際に動かす。
# {"責務":{"TTTArchTest":"ttt の形・因果性・1 ステップの学習・保存と読込で出力が一致すること・生成の長さを試験する"},
#  "処理":["モデルを直接作って形と因果性を調べる","1 ステップの学習で損失が有限になり、重みが動くことを調べる","一時フォルダに保存し、読み直して出力を比べる","生成の長さと語彙の範囲を調べる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import math
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ttt_arch  # noqa: E402

D, LAYERS, HEADS, VOCAB = 16, 2, 2, 256


# {"責務":{"TTTArchTest":"ttt の形・因果性・学習・保存と読込・生成を試験する"}}
class TTTArchTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダを作り、乱数の種を固定する"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        torch.manual_seed(0)

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def _model(self):
        # {"責務":{"_model":"試験用の小さな ttt モデルを作る"},"戻り値":{"model":"TTTLM（評価モード）"}}
        return ttt_arch.TTTLM(D, LAYERS, HEADS, VOCAB).eval()

    def test_forward_shape_and_length_independence(self):
        # {"責務":{"test_forward_shape_and_length_independence":"出力の形が（batch, T, vocab）になり、違う長さの系列でも動く"}}
        m = self._model()
        with torch.no_grad():
            self.assertEqual(tuple(m(torch.randint(0, VOCAB, (2, 7))).shape), (2, 7, VOCAB))
            self.assertEqual(tuple(m(torch.randint(0, VOCAB, (1, 40))).shape), (1, 40, VOCAB))

    def test_causal_future_tokens_do_not_change_past(self):
        # {"責務":{"test_causal_future_tokens_do_not_change_past":"後ろの語彙を変えても、前の位置の出力は変わらない（内側の更新も因果的）"}}
        m = self._model()
        a = torch.randint(0, VOCAB, (1, 12))
        b = a.clone()
        b[0, 7:] = (b[0, 7:] + 1) % VOCAB
        with torch.no_grad():
            self.assertTrue(torch.allclose(m(a)[:, :7], m(b)[:, :7], atol=1e-5))
            self.assertFalse(torch.allclose(m(a)[:, 7:], m(b)[:, 7:], atol=1e-5))

    def test_one_train_step_returns_finite_loss_and_moves_weights(self):
        # {"責務":{"test_one_train_step_returns_finite_loss_and_moves_weights":"1 ステップの学習で有限の損失が出て、重みが動く"}}
        m = ttt_arch.TTTLM(D, LAYERS, HEADS, VOCAB).train()
        opt = torch.optim.AdamW(m.parameters(), lr=1e-2)
        before = {k: v.detach().clone() for k, v in m.state_dict().items()}
        x = torch.randint(0, VOCAB, (4, 9))
        logits = m(x[:, :-1])
        loss = torch.nn.functional.cross_entropy(logits.reshape(-1, VOCAB), x[:, 1:].reshape(-1))
        self.assertTrue(math.isfinite(loss.item()))
        loss.backward()
        opt.step()
        after = m.state_dict()
        moved = [k for k in before if not torch.equal(before[k], after[k])]
        self.assertTrue(len(moved) > 0)
        # 内側の学習率も勾配を受けて動くこと（TTT の核となる経路）
        self.assertTrue(not torch.equal(before["blocks.0.time.eta_raw"], after["blocks.0.time.eta_raw"]))

    def test_save_and_load_give_same_output(self):
        # {"責務":{"test_save_and_load_give_same_output":"重みを保存して読み直すと、同じ入力で出力が一致する"}}
        m = self._model()
        path = self.root / "model.pt"
        torch.save(m.state_dict(), path)
        fresh = ttt_arch.TTTLM(D, LAYERS, HEADS, VOCAB).eval()
        fresh.load_state_dict(torch.load(path, weights_only=True))
        x = torch.randint(0, VOCAB, (2, 9))
        with torch.no_grad():
            self.assertTrue(torch.allclose(m(x), fresh(x), atol=1e-6))

    def test_generate_has_requested_length_and_valid_ids(self):
        # {"責務":{"test_generate_has_requested_length_and_valid_ids":"生成は指定の長さになり、語彙の範囲の番号だけを返す"}}
        m = self._model()
        out = ttt_arch.greedy_generate(m, [1, 2, 3], 5)
        self.assertEqual(len(out), 5)
        self.assertTrue(all(isinstance(i, int) and 0 <= i < VOCAB for i in out))
        self.assertEqual(ttt_arch.greedy_generate(m, [7], 0), [])

    def test_generate_rejects_empty_prompt(self):
        # {"責務":{"test_generate_rejects_empty_prompt":"空の prompt は ValueError になる"}}
        with self.assertRaises(ValueError):
            ttt_arch.greedy_generate(self._model(), [], 3)

    def test_invalid_head_count_raises(self):
        # {"責務":{"test_invalid_head_count_raises":"d が n_head で割り切れない時は ValueError になる"}}
        with self.assertRaises(ValueError):
            ttt_arch.TTTLM(D, LAYERS, 3, VOCAB)


if __name__ == "__main__":
    unittest.main()
