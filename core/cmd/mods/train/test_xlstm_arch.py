#!/usr/bin/env python3
# xLSTM 風の言語モデル（xlstm_arch）の試験。小さな偽のデータで、形・因果性・保存と読込・1 ステップ以上の学習・長さ通りの生成を実際に動かす。
# {"責務":{"XLSTMArchTest":"形、因果性、保存と読込で出力が一致すること、学習が 1 ステップ以上動くこと、生成が指定の長さで出ることを確かめる"},"処理":["モデルを直接作って形と因果性を調べる","一時フォルダに保存し、読み直して出力を比べる","小さな学習を回してパラメータが動き、損失が有限であることを調べる","貪欲法で生成し、長さを調べる"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import math
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xlstm_arch  # noqa: E402

TEXT = ("the quick brown fox jumps over the lazy dog. " * 40)


# {"責務":{"greedy_generate":"学習の経路に頼らず、貪欲法で語を n 個足す（試験用の小さな生成）"},"引数":{"model":"XLSTMLM","prompt":"（1, T）の語彙の番号","n":"足す語の数"},"戻り値":{"ids":"（1, T + n）の語彙の番号"},"副作用":"なし","エラー":"なし"}
def greedy_generate(model, prompt, n):
    # 毎回、全体の系列を通して最後の位置の最大の語を足す
    ids = prompt
    with torch.no_grad():
        for _ in range(n):
            nxt = model(ids)[:, -1].argmax(dim=-1, keepdim=True)
            ids = torch.cat([ids, nxt], dim=1)
    return ids


# {"責務":{"XLSTMArchTest":"xlstm の形・因果性・保存と読込・1 ステップの学習・生成の長さを試験する"}}
class XLSTMArchTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダと学習データ（バイト列）を作る"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = torch.tensor(list(TEXT.encode("utf-8")), dtype=torch.long)

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def _model(self):
        # {"責務":{"_model":"試験用の小さな xLSTM を作る"},"戻り値":{"model":"XLSTMLM（乱数の種は固定）"}}
        torch.manual_seed(0)
        return xlstm_arch.XLSTMLM(16, 2, 2, 256)

    def test_forward_shape_and_length_independence(self):
        # {"責務":{"test_forward_shape_and_length_independence":"出力の形が（batch, T, vocab）になり、学習時と違う長さの系列でも動く"}}
        m = self._model().eval()
        with torch.no_grad():
            self.assertEqual(tuple(m(torch.randint(0, 256, (2, 7))).shape), (2, 7, 256))
            self.assertEqual(tuple(m(torch.randint(0, 256, (1, 40))).shape), (1, 40, 256))

    def test_causal_future_tokens_do_not_change_past(self):
        # {"責務":{"test_causal_future_tokens_do_not_change_past":"後ろの語彙を変えても、前の位置の出力は変わらない（再帰状態も因果的）"}}
        m = self._model().eval()
        a = torch.randint(0, 256, (1, 12))
        b = a.clone()
        b[0, 7:] = (b[0, 7:] + 1) % 256
        with torch.no_grad():
            self.assertTrue(torch.allclose(m(a)[:, :7], m(b)[:, :7], atol=1e-5))
            self.assertFalse(torch.allclose(m(a)[:, 7:], m(b)[:, 7:], atol=1e-5))

    def test_save_and_load_give_same_output(self):
        # {"責務":{"test_save_and_load_give_same_output":"重みを保存して読み直すと、同じ入力で出力が一致する"}}
        m = self._model()
        path = self.root / "model.pt"
        torch.save(m.state_dict(), path)
        fresh = xlstm_arch.XLSTMLM(16, 2, 2, 256)
        fresh.load_state_dict(torch.load(path, weights_only=True))
        x = torch.randint(0, 256, (2, 9))
        with torch.no_grad():
            self.assertTrue(torch.allclose(m.eval()(x), fresh.eval()(x), atol=1e-6))

    def test_train_steps_update_parameters_with_finite_loss(self):
        # {"責務":{"test_train_steps_update_parameters_with_finite_loss":"学習を 1 ステップ以上回すと、損失が有限で、パラメータが動く"}}
        m = self._model().train()
        opt = torch.optim.AdamW(m.parameters(), lr=1e-2)
        before = m.head.weight.detach().clone()
        losses = []
        for step in range(2):
            idx = torch.randint(0, self.data.numel() - 17, (4,))
            batch = torch.stack([self.data[i:i + 17] for i in idx.tolist()])
            logits = m(batch[:, :-1])
            loss = torch.nn.functional.cross_entropy(logits.reshape(-1, 256), batch[:, 1:].reshape(-1))
            opt.zero_grad()
            loss.backward()
            opt.step()
            losses.append(loss.item())
        self.assertTrue(all(math.isfinite(v) for v in losses))
        self.assertFalse(torch.equal(before, m.head.weight.detach()))

    def test_generation_has_requested_length(self):
        # {"責務":{"test_generation_has_requested_length":"貪欲法の生成で、指定した数だけ語が増え、語彙の範囲に収まる"}}
        m = self._model().eval()
        prompt = torch.randint(0, 256, (1, 4))
        out = greedy_generate(m, prompt, 10)
        self.assertEqual(tuple(out.shape), (1, 14))
        self.assertTrue(bool(((out >= 0) & (out < 256)).all()))


if __name__ == "__main__":
    unittest.main()
