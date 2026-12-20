#!/usr/bin/env python3
# S4（対角近似の状態空間）の層と言語モデルの試験。前向きの形、保存と読み込みの一致、学習の 1 ステップ、畳み込みと再帰の一致、trainer の配線を確かめる。
# {"責務":{"S4ArchTest":"S4 の形・保存読込・学習の 1 ステップ・畳み込みと再帰の一致・trainer への配線を確かめる"},"処理":["小さな S4LM を固定の種で作り、出力の形を見る","保存した重みを読み込み、同じ入力で出力が一致することを見る","1 ステップの学習が有限の損失を返すことを見る","核の畳み込みが逐次の再帰と一致することを見る","trainer.make_model が arch s4 で S4LM を作ることを見る"],"引数":[],"戻り値":[],"副作用":{"ファイル":"保存の確認は一時ディレクトリにだけ書く"}}
import math
import sys
import tempfile
import unittest
from pathlib import Path

import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s4_arch  # noqa: E402
import trainer  # noqa: E402

VOCAB = 260


# {"責務":{"train_step":"言語モデルの 1 ステップ（次の語彙の交差エントロピー）を計算し、重みを 1 回更新して損失を返す"},"処理":["入力を 1 つずらして目標を作る","交差エントロピーを計算し、逆伝播と更新をする"],"引数":{"model":"S4LM","opt":"最適化器","x":"語彙の番号（batch, T）"},"戻り値":{"loss":"損失の数値"},"副作用":{"重み":"最適化器で 1 回更新する"},"エラー":"なし"}
def train_step(model, opt, x):
    logits = model(x[:, :-1])
    loss = F.cross_entropy(logits.reshape(-1, logits.size(-1)), x[:, 1:].reshape(-1))
    opt.zero_grad()
    loss.backward()
    opt.step()
    return float(loss.item())


class S4ArchTest(unittest.TestCase):
    # {"責務":{"S4ArchTest":"S4 の形・保存読込・学習の 1 ステップ・畳み込みと再帰の一致・配線を確かめる"},"処理":["固定の種で層とモデルを作る","各試験で入力と期待値を比べる"],"引数":[],"戻り値":[],"副作用":{"ファイル":"保存の試験だけ一時ディレクトリに書く"}}

    def test_forward_shape(self):
        # 出力は（batch, T, 語彙）になり、T が変わっても同じ層で動く
        torch.manual_seed(0)
        m = s4_arch.S4LM(16, 2, VOCAB, n_state=8)
        out = m(torch.randint(0, VOCAB, (3, 7)))
        self.assertEqual(tuple(out.shape), (3, 7, VOCAB))
        out2 = m(torch.randint(0, VOCAB, (2, 11)))
        self.assertEqual(tuple(out2.shape), (2, 11, VOCAB))

    def test_save_and_load_keep_output(self):
        # 保存した重みを新しいモデルに読み込むと、同じ入力で出力が一致する
        torch.manual_seed(0)
        m = s4_arch.S4LM(16, 2, VOCAB, n_state=8)
        x = torch.randint(0, VOCAB, (2, 9))
        with torch.no_grad():
            before = m(x).clone()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "s4.pt"
            torch.save(m.state_dict(), path)
            torch.manual_seed(123)  # 読み込み先は別の乱数で作り、読込で一致することを見る
            m2 = s4_arch.S4LM(16, 2, VOCAB, n_state=8)
            m2.load_state_dict(torch.load(path, weights_only=True))
        with torch.no_grad():
            after = m2(x)
        self.assertTrue(torch.allclose(before, after, atol=1e-6))

    def test_one_train_step_returns_finite_loss(self):
        # 小さな設定で学習の 1 ステップを行い、有限の損失が返り、重みが動く
        torch.manual_seed(0)
        m = s4_arch.S4LM(8, 1, VOCAB, n_state=4)
        opt = torch.optim.AdamW(m.parameters(), lr=1e-2)
        x = torch.randint(0, VOCAB, (2, 12))
        before = m.head.weight.detach().clone()
        loss = train_step(m, opt, x)
        self.assertTrue(math.isfinite(loss))
        self.assertGreater(loss, 0.0)
        self.assertFalse(torch.equal(before, m.head.weight.detach()))

    def test_convolution_matches_recurrence(self):
        # 核による畳み込みが、状態の逐次の再帰（h = da h + b u、y = C h）と一致する
        torch.manual_seed(0)
        layer = s4_arch.S4Layer(3, n_state=4)
        T = 6
        u = torch.randn(1, 3, T)
        with torch.no_grad():
            k = layer.kernel(T)  # (d, T)
            conv = torch.fft.irfft(torch.fft.rfft(u, n=2 * T) * torch.fft.rfft(k, n=2 * T), n=2 * T)[..., :T]
            dt = torch.exp(layer.log_dt).unsqueeze(-1)
            a = -torch.exp(layer.log_neg_a)
            da = torch.exp(dt * a)
            b_bar = (da - 1.0) / a
            state = torch.zeros(3, 4)
            rec = []
            for t in range(T):
                state = da * state + b_bar * u[0, :, t].unsqueeze(-1)
                rec.append((layer.C * state).sum(-1))
            rec = torch.stack(rec, dim=-1)  # (d, T)
        self.assertTrue(torch.allclose(conv[0], rec, atol=1e-5))

    def test_trainer_builds_s4_arch(self):
        # trainer の配線: arch s4 は ARCHES に入り、make_model で S4LM を作る
        self.assertIn("s4", trainer.ARCHES)
        cfg = {"arch": "s4", "d_model": 8, "n_layer": 1, "tokenizer": "bytes", "vocab_merges": 0}
        m = trainer.make_model(cfg)
        self.assertIsInstance(m, s4_arch.S4LM)


if __name__ == "__main__":
    unittest.main()
