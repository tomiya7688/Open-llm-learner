#!/usr/bin/env python3
# Mamba 風の言語モデル（arch "mamba"）の試験。小さな偽のデータで、学習の 1 ステップ以上・保存と読込で出力が一致すること・生成が指定の長さで出ることを実際に動かして確かめる。
# {"責務":{"MambaArchTest":"学習の 1 ステップ以上が有限の損失で動くこと、保存と読込で出力が一致すること、生成が長さ通りに出ることを試験する"},
#  "処理":["モデルを直接作り、数ステップの学習で損失が有限でパラメータが動くことを調べる","一時フォルダに重みを保存し、読み直した出力を比べる","貪欲法で生成し、出力の長さを調べる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mamba_arch  # noqa: E402

VOCAB = 256
D_MODEL = 16
LAYERS = 2
N_HEAD = 2
TEXT = ("the quick brown fox jumps over the lazy dog. " * 8)


# {"責務":{"greedy_generate":"試験用の貪欲法の生成。毎回全系列を通して最後の位置の最大の語彙を足す"},"引数":{"model":"言語モデル","prompt":"（1, T）の語彙の番号","n":"生成する語の数"},"戻り値":{"ids":"（1, T + n）の語彙の番号"},"副作用":"なし","エラー":"なし"}
def greedy_generate(model, prompt, n):
    # 生成は学習の経路と別に、試験の中だけで行う（arch 側へ生成の API は足さない）
    ids = prompt
    with torch.no_grad():
        for _ in range(n):
            nxt = model(ids)[:, -1].argmax(dim=-1, keepdim=True)
            ids = torch.cat([ids, nxt], dim=1)
    return ids


# {"責務":{"MambaArchTest":"mamba の学習・保存と読込・生成の長さを試験する"}}
class MambaArchTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダと学習に使う語彙の列を作る"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.tokens = torch.tensor(list(TEXT.encode("utf-8")), dtype=torch.long)

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def _model(self):
        # {"責務":{"_model":"試験用の小さな mamba を作る"},"戻り値":{"m":"MambaLM"}}
        return mamba_arch.MambaLM(D_MODEL, LAYERS, N_HEAD, VOCAB)

    def test_train_steps_give_finite_loss_and_move_parameters(self):
        # {"責務":{"test_train_steps_give_finite_loss_and_move_parameters":"数ステップの学習で損失が有限で、パラメータが更新される"}}
        torch.manual_seed(0)
        m = self._model().train()
        opt = torch.optim.AdamW(m.parameters(), lr=1e-2)
        before = [p.detach().clone() for p in m.parameters()]
        ctx = 16
        losses = []
        for step in range(2):
            x = self.tokens[step:step + ctx].unsqueeze(0)
            y = self.tokens[step + 1:step + ctx + 1].unsqueeze(0)
            logits = m(x)
            loss = F.cross_entropy(logits.reshape(-1, VOCAB), y.reshape(-1))
            opt.zero_grad()
            loss.backward()
            opt.step()
            losses.append(loss.item())
        self.assertTrue(all(torch.isfinite(torch.tensor(losses))))
        moved = any(not torch.equal(b, p.detach()) for b, p in zip(before, m.parameters()))
        self.assertTrue(moved)

    def test_save_and_load_give_same_output(self):
        # {"責務":{"test_save_and_load_give_same_output":"重みを保存して別のモデルに読み直すと、同じ入力で出力が一致する"}}
        torch.manual_seed(0)
        m = self._model().eval()
        path = self.root / "model.pt"
        torch.save(m.state_dict(), path)
        fresh = self._model().eval()
        fresh.load_state_dict(torch.load(path, weights_only=True))
        x = torch.randint(0, VOCAB, (2, 9))
        with torch.no_grad():
            self.assertTrue(torch.allclose(m(x), fresh(x), atol=1e-6))

    def test_generation_has_requested_length(self):
        # {"責務":{"test_generation_has_requested_length":"貪欲法の生成が、指定した数だけ語を足した長さで出る"}}
        torch.manual_seed(0)
        m = self._model().eval()
        prompt = self.tokens[:5].unsqueeze(0)
        out = greedy_generate(m, prompt, 7)
        self.assertEqual(tuple(out.shape), (1, 5 + 7))
        self.assertTrue(torch.equal(out[:, :5], prompt))
        self.assertTrue(bool(((out >= 0) & (out < VOCAB)).all()))

    def test_output_shape_and_finite_for_various_lengths(self):
        # {"責務":{"test_output_shape_and_finite_for_various_lengths":"系列の長さに従う形で、出力が有限である"}}
        torch.manual_seed(0)
        m = self._model().eval()
        with torch.no_grad():
            for length in (1, 5, 40):
                y = m(torch.randint(0, VOCAB, (1, length)))
                self.assertEqual(tuple(y.shape), (1, length, VOCAB))
                self.assertTrue(torch.isfinite(y).all().item())


if __name__ == "__main__":
    unittest.main()
