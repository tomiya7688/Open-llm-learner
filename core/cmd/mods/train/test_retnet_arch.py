#!/usr/bin/env python3
# RetNet（保持の層と言語モデル）の試験。前向きの形、並列形と再帰形の一致、因果性、保存と読み込みの一致、学習の 1 ステップ、trainer の配線を確かめる。
# {"責務":{"RetNetArchTest":"RetNet の形・並列と再帰の一致・因果性・保存読込・学習の 1 ステップ・trainer への配線を確かめる"},"処理":["小さな RetNetLM を固定の種で作り、出力の形を見る","並列形と再帰形の出力が一致することを見る","未来の位置を変えても過去の出力が変わらないことを見る","保存した重みを読み込み、同じ入力で出力が一致することを見る","1 ステップの学習が有限の損失を返すことを見る","trainer.make_model が arch retnet で RetNetLM を作ることを見る"],"引数":[],"戻り値":[],"副作用":{"ファイル":"保存の試験だけ一時ディレクトリに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retnet_arch  # noqa: E402
import trainer  # noqa: E402

VOCAB = 260


# {"責務":{"train_step":"言語モデルの 1 ステップ（次の語彙の交差エントロピー）を計算し、重みを 1 回更新して損失を返す"},"処理":["入力を 1 つずらして目標を作る","交差エントロピーを計算し、逆伝播と更新をする"],"引数":{"model":"RetNetLM","opt":"最適化器","x":"語彙の番号（batch, T）"},"戻り値":{"loss":"損失の数値"},"副作用":{"重み":"最適化器で 1 回更新する"},"エラー":"なし"}
def train_step(model, opt, x):
    logits = model(x[:, :-1])
    loss = F.cross_entropy(logits.reshape(-1, logits.size(-1)), x[:, 1:].reshape(-1))
    opt.zero_grad()
    loss.backward()
    opt.step()
    return float(loss.item())


class RetNetArchTest(unittest.TestCase):
    # {"責務":{"RetNetArchTest":"RetNet の形・並列と再帰の一致・因果性・保存読込・学習の 1 ステップ・配線を確かめる"},"処理":["固定の種で層とモデルを作る","各試験で入力と期待値を比べる"],"引数":[],"戻り値":[],"副作用":{"ファイル":"保存の試験だけ一時ディレクトリに書く"}}

    def test_forward_shape(self):
        # 出力は（batch, T, 語彙）になり、T が変わっても同じモデルで動く
        torch.manual_seed(0)
        m = retnet_arch.RetNetLM(16, 2, VOCAB, n_head=2)
        out = m(torch.randint(0, VOCAB, (3, 7)))
        self.assertEqual(tuple(out.shape), (3, 7, VOCAB))
        out2 = m(torch.randint(0, VOCAB, (2, 11)))
        self.assertEqual(tuple(out2.shape), (2, 11, VOCAB))

    def test_parallel_matches_recurrent(self):
        # 同じ層で、並列形と再帰形の出力が一致する（減衰つきの保持の二つの計算が同じ結果になる）
        torch.manual_seed(0)
        layer = retnet_arch.RetentionLayer(12, n_head=3)
        x = torch.randn(2, 9, 12)
        with torch.no_grad():
            par = layer(x, mode="parallel")
            rec = layer(x, mode="recurrent")
        self.assertEqual(tuple(par.shape), (2, 9, 12))
        self.assertTrue(torch.allclose(par, rec, atol=1e-5))

    def test_causal_future_does_not_change_past(self):
        # 未来の位置の入力を変えても、過去の位置の出力は変わらない（因果性）
        torch.manual_seed(0)
        m = retnet_arch.RetNetLM(16, 2, VOCAB, n_head=2)
        x = torch.randint(0, VOCAB, (1, 10))
        y = x.clone()
        y[:, 6:] = (y[:, 6:] + 1) % VOCAB
        with torch.no_grad():
            a = m(x)
            b = m(y)
        self.assertTrue(torch.allclose(a[:, :6], b[:, :6], atol=1e-5))

    def test_save_and_load_keep_output(self):
        # 保存した重みを新しいモデルに読み込むと、同じ入力で出力が一致する
        torch.manual_seed(0)
        m = retnet_arch.RetNetLM(16, 2, VOCAB, n_head=2)
        x = torch.randint(0, VOCAB, (2, 9))
        with torch.no_grad():
            before = m(x).clone()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "retnet.pt"
            torch.save(m.state_dict(), path)
            torch.manual_seed(123)  # 読み込み先は別の乱数で作り、読込で一致することを見る
            m2 = retnet_arch.RetNetLM(16, 2, VOCAB, n_head=2)
            m2.load_state_dict(torch.load(path, weights_only=True))
        with torch.no_grad():
            after = m2(x)
        self.assertTrue(torch.allclose(before, after, atol=1e-6))

    def test_one_train_step_returns_finite_loss(self):
        # 小さな設定で学習の 1 ステップを行い、有限の損失が返り、重みが動く
        torch.manual_seed(0)
        m = retnet_arch.RetNetLM(16, 1, VOCAB, n_head=2)
        opt = torch.optim.AdamW(m.parameters(), lr=1e-2)
        before = m.head.weight.detach().clone()
        x = torch.randint(0, VOCAB, (2, 9))
        loss = train_step(m, opt, x)
        self.assertTrue(torch.isfinite(torch.tensor(loss)))
        self.assertFalse(torch.equal(before, m.head.weight.detach()))

    def test_trainer_builds_retnet_arch(self):
        # trainer の配線: arch retnet は ARCHES に入り、make_model で RetNetLM を作る
        self.assertIn("retnet", trainer.ARCHES)
        cfg = {"arch": "retnet", "d_model": 8, "n_layer": 1, "n_head": 2, "tokenizer": "bytes", "vocab_merges": 0}
        m = trainer.make_model(cfg)
        self.assertIsInstance(m, retnet_arch.RetNetLM)


if __name__ == "__main__":
    unittest.main()
