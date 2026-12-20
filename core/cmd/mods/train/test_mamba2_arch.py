#!/usr/bin/env python3
# Mamba-2 風の言語モデル（arch "mamba2"）の試験。小さな偽のデータで、形・因果性・保存と読み込み・1 ステップの学習・生成の長さを実際に動かす。
# {"責務":{"Mamba2ArchTest":"前向きの形、因果性、1 ステップの学習（重みが動き損失が有限）、保存と読込で出力が一致すること、生成が指定の長さで出ることを確かめる"},
#  "処理":["モデルを直接作って形と因果性を調べる","メモリ上で数ステップ学習し、重みと損失を調べる","一時フォルダに保存し、読み直して出力を比べる","貪欲法で生成し、長さと語彙の範囲を調べる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"},
#  "補足":["trainer.py の arch の登録は親が行う。この試験は mamba2_arch を直接使う"]}
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mamba2_arch  # noqa: E402

TEXT = ("the quick brown fox jumps over the lazy dog. " * 40)
CONTEXT = 16
BATCH = 4
VOCAB = 256


# {"責務":{"_batch":"学習データから、次の語を当てる入力と正解の組を作る"},"引数":{"data":"語彙の番号の 1 次元の列","gen":"乱数の生成器"},"戻り値":{"x":"（BATCH, CONTEXT）の入力","y":"（BATCH, CONTEXT）の正解"},"副作用":"なし","エラー":"なし"}
def _batch(data, gen):
    # 開始位置を乱数で選び、一つずらした列を正解にする
    starts = torch.randint(0, len(data) - CONTEXT - 1, (BATCH,), generator=gen)
    x = torch.stack([data[s:s + CONTEXT] for s in starts.tolist()])
    y = torch.stack([data[s + 1:s + CONTEXT + 1] for s in starts.tolist()])
    return x, y


# {"責務":{"_train":"小さなモデルを、与えた回数だけ学習（AdamW と交差エントロピー）させ、各回の損失を返す"},"引数":{"model":"学習するモデル","steps":"学習の回数"},"戻り値":{"losses":"各回の損失（float）の列"},"副作用":"モデルの重みを更新する","エラー":"なし"}
def _train(model, steps):
    data = torch.tensor(list(TEXT.encode("utf-8")), dtype=torch.long)
    gen = torch.Generator().manual_seed(0)
    opt = torch.optim.AdamW(model.parameters(), lr=1e-2)
    model.train()
    losses = []
    for _ in range(steps):
        x, y = _batch(data, gen)
        loss = F.cross_entropy(model(x).reshape(-1, VOCAB), y.reshape(-1))
        opt.zero_grad()
        loss.backward()
        opt.step()
        losses.append(loss.item())
    return losses


# {"責務":{"_greedy":"貪欲法で一語ずつ選び、指定の長さの系列を作る（文脈は全体を入れる）"},"引数":{"model":"評価するモデル","prompt":"語彙の番号の列（list）","n":"追加する語の数"},"戻り値":{"ids":"prompt に生成した語を足した列（list）"},"副作用":"なし","エラー":"なし"}
def _greedy(model, prompt, n):
    ids = list(prompt)
    model.eval()
    with torch.no_grad():
        for _ in range(n):
            logits = model(torch.tensor([ids], dtype=torch.long))
            ids.append(int(logits[0, -1].argmax().item()))
    return ids


# {"責務":{"Mamba2ArchTest":"mamba2 の形・因果性・学習・保存と読込・生成の長さを試験する"}}
class Mamba2ArchTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダを作り、試験の既定の乱数を固定する"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        torch.manual_seed(0)

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def _model(self):
        # {"責務":{"_model":"試験用の小さな mamba2 を作る"},"戻り値":{"m":"Mamba2LM（d 16・2 層・2 頭）"}}
        torch.manual_seed(0)
        return mamba2_arch.Mamba2LM(16, 2, 2, VOCAB)

    def test_forward_shape_and_length_independence(self):
        # {"責務":{"test_forward_shape_and_length_independence":"出力の形が（batch, T, vocab）になり、学習時と違う長さの系列でも動く"}}
        m = self._model().eval()
        with torch.no_grad():
            self.assertEqual(tuple(m(torch.randint(0, VOCAB, (2, 7))).shape), (2, 7, VOCAB))
            self.assertEqual(tuple(m(torch.randint(0, VOCAB, (1, 40))).shape), (1, 40, VOCAB))

    def test_causal_future_tokens_do_not_change_past(self):
        # {"責務":{"test_causal_future_tokens_do_not_change_past":"後ろの語彙を変えても、前の位置の出力は変わらない（双対形も因果的）"}}
        m = self._model().eval()
        a = torch.randint(0, VOCAB, (1, 12))
        b = a.clone()
        b[0, 7:] = (b[0, 7:] + 1) % VOCAB
        with torch.no_grad():
            self.assertTrue(torch.allclose(m(a)[:, :7], m(b)[:, :7], atol=1e-5))
            self.assertFalse(torch.allclose(m(a)[:, 7:], m(b)[:, 7:], atol=1e-5))

    def test_one_train_step_returns_finite_loss_and_updates_weights(self):
        # {"責務":{"test_one_train_step_returns_finite_loss_and_updates_weights":"1 ステップ以上の学習で損失が有限になり、重みが動く"}}
        m = self._model()
        before = [p.detach().clone() for p in m.parameters()]
        losses = _train(m, 2)
        self.assertEqual(len(losses), 2)
        self.assertTrue(all(math.isfinite(v) for v in losses))
        moved = any(not torch.equal(b, p.detach()) for b, p in zip(before, m.parameters()))
        self.assertTrue(moved)

    def test_save_and_load_give_same_output(self):
        # {"責務":{"test_save_and_load_give_same_output":"学習して保存した重みを読み直すと、同じ入力で出力が一致する"}}
        m = self._model()
        _train(m, 2)
        out = self.root / "out"
        out.mkdir()
        cfg = {"arch": "mamba2", "d_model": 16, "n_layer": 2, "n_head": 2, "vocab": VOCAB}
        (out / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
        torch.save(m.state_dict(), out / "model.pt")
        saved = json.loads((out / "config.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["arch"], "mamba2")
        fresh = mamba2_arch.Mamba2LM(saved["d_model"], saved["n_layer"], saved["n_head"], saved["vocab"])
        fresh.load_state_dict(torch.load(out / "model.pt", weights_only=True))
        x = torch.randint(0, VOCAB, (2, 9))
        with torch.no_grad():
            self.assertTrue(torch.allclose(m.eval()(x), fresh.eval()(x), atol=1e-6))

    def test_generation_has_requested_length(self):
        # {"責務":{"test_generation_has_requested_length":"貪欲法の生成は、指定の数だけ語を足し、語彙の範囲に収まる（文脈の長さを超えても動く）"}}
        m = self._model()
        prompt = [ord(c) for c in "the q"]
        ids = _greedy(m, prompt, 40)
        self.assertEqual(len(ids), len(prompt) + 40)
        self.assertEqual(ids[:len(prompt)], prompt)
        self.assertTrue(all(0 <= v < VOCAB for v in ids))


if __name__ == "__main__":
    unittest.main()
