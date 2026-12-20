#!/usr/bin/env python3
# Gated DeltaNet 風の言語モデル（arch "gated_deltanet"）の試験。形と因果性、1 ステップの学習で重みが動くこと、保存と読込で出力が一致すること、生成の長さを実際に動かして確かめる。
# {"責務":{"GatedDeltaNetArchTest":"形・因果性・1 ステップの学習・保存と読込・生成の長さを試験する"},
#  "処理":["モデルを直接作って形と因果性を調べる","1 ステップの最適化で重みが変わることを調べる","一時フォルダに保存し、読み直して出力を比べる","貪欲法の生成で長さを調べる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import math
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gated_deltanet_arch  # noqa: E402

D, LAYERS, N_HEAD, VOCAB = 16, 2, 2, 256


# {"責務":{"make_model":"試験用の小さなモデルを、乱数の種を固定して作る"},"引数":{"seed":"乱数の種"},"戻り値":{"model":"GatedDeltaNetLM"},"副作用":"乱数の状態を変える","エラー":"なし"}
def make_model(seed=0):
    torch.manual_seed(seed)
    return gated_deltanet_arch.GatedDeltaNetLM(D, LAYERS, N_HEAD, VOCAB)


# {"責務":{"GatedDeltaNetArchTest":"gated_deltanet の形・因果性・学習・保存と読込・生成を試験する"}}
class GatedDeltaNetArchTest(unittest.TestCase):
    # {"責務":{"test_forward_shape_and_length_independence":"出力の形が（batch, T, vocab）になり、長さの違う系列でも動く"},"処理":["短い系列と長い系列で前向きを通す","形を比べる"],"引数":[],"戻り値":"なし","副作用":"なし","エラー":"なし"}
    def test_forward_shape_and_length_independence(self):
        m = make_model().eval()
        with torch.no_grad():
            self.assertEqual(tuple(m(torch.randint(0, VOCAB, (2, 7))).shape), (2, 7, VOCAB))
            self.assertEqual(tuple(m(torch.randint(0, VOCAB, (1, 40))).shape), (1, 40, VOCAB))

    # {"責務":{"test_causal_future_tokens_do_not_change_past":"後ろの語彙を変えても、前の位置の出力は変わらない（状態は過去だけから作られる）"},"処理":["系列の後ろを変えた入力を作る","前の位置の出力が一致し、後ろの位置は変わることを確かめる"],"引数":[],"戻り値":"なし","副作用":"なし","エラー":"なし"}
    def test_causal_future_tokens_do_not_change_past(self):
        m = make_model().eval()
        a = torch.randint(0, VOCAB, (1, 12))
        b = a.clone()
        b[0, 7:] = (b[0, 7:] + 1) % VOCAB
        with torch.no_grad():
            self.assertTrue(torch.allclose(m(a)[:, :7], m(b)[:, :7], atol=1e-5))
            self.assertFalse(torch.allclose(m(a)[:, 7:], m(b)[:, 7:], atol=1e-5))

    # {"責務":{"test_one_train_step_moves_weights":"1 ステップの最適化で損失が有限になり、重みが変わる"},"処理":["損失を計算して逆伝播する","AdamW で 1 ステップ進める","学習前後で重みを比べる"],"引数":[],"戻り値":"なし","副作用":"なし","エラー":"なし"}
    def test_one_train_step_moves_weights(self):
        m = make_model().train()
        before = {n: p.detach().clone() for n, p in m.named_parameters()}
        opt = torch.optim.AdamW(m.parameters(), lr=1e-2)
        x = torch.randint(0, VOCAB, (4, 16))
        logits = m(x[:, :-1])
        loss = torch.nn.functional.cross_entropy(logits.reshape(-1, VOCAB), x[:, 1:].reshape(-1))
        self.assertTrue(math.isfinite(loss.item()))
        opt.zero_grad()
        loss.backward()
        opt.step()
        moved = [n for n, p in m.named_parameters() if not torch.equal(before[n], p.detach())]
        self.assertGreater(len(moved), 0)
        self.assertTrue(all(torch.isfinite(p).all().item() for p in m.parameters()))

    # {"責務":{"test_save_and_load_give_same_output":"保存した重みを新しいモデルに読み込むと、同じ入力で出力が一致する"},"処理":["重みを一時フォルダに保存する","同じ設定の新しいモデルに読み込む","同じ入力で出力を比べる"],"引数":[],"戻り値":"なし","副作用":{"ファイル":"一時フォルダに書く"},"エラー":"なし"}
    def test_save_and_load_give_same_output(self):
        m = make_model(seed=1).eval()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "model.pt"
            torch.save(m.state_dict(), path)
            fresh = gated_deltanet_arch.GatedDeltaNetLM(D, LAYERS, N_HEAD, VOCAB)
            fresh.load_state_dict(torch.load(path, weights_only=True))
            fresh.eval()
        x = torch.randint(0, VOCAB, (2, 9))
        with torch.no_grad():
            self.assertTrue(torch.allclose(m(x), fresh(x), atol=1e-6))

    # {"責務":{"test_generate_length":"貪欲法の生成で、先頭の系列を保ったまま指定の数だけ語彙が増える"},"処理":["一件と二件の先頭の系列で生成する","長さと先頭の内容を確かめる","生成数 0 では変わらないことを確かめる"],"引数":[],"戻り値":"なし","副作用":"なし","エラー":"なし"}
    def test_generate_length(self):
        m = make_model().eval()
        prompt = torch.randint(0, VOCAB, (1, 3))
        out = m.generate(prompt, 5)
        self.assertEqual(tuple(out.shape), (1, 8))
        self.assertTrue(torch.equal(out[:, :3], prompt))
        out2 = m.generate(torch.randint(0, VOCAB, (2, 1)), 4)
        self.assertEqual(tuple(out2.shape), (2, 5))
        self.assertEqual(tuple(m.generate(prompt, 0).shape), (1, 3))


if __name__ == "__main__":
    unittest.main()
