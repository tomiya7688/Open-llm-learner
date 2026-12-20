#!/usr/bin/env python3
# H-Net 風の言語モデル（動的な文字列分割と階層処理）の試験。小さな設定で、区切りの規則・形・因果性・1 ステップの学習・保存と読込・生成の長さを実際に動かす。
# {"責務":{"HNetArchTest":"区切りの規則、形、因果性、1 ステップの学習で重みが動くこと、保存と読込で出力が一致すること、生成の長さを試験する"},
#  "処理":["区切りの規則で作ったまとまりの番号を確かめる","形と長さに依らない形を調べる","未来のバイトを変えても前の位置の出力が変わらないことを調べる","1 ステップの学習で重みが動き、損失が有限であることを調べる","一時フォルダに保存して読み直し、出力を比べる","貪欲法の生成で長さを調べる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hnet_arch  # noqa: E402


# {"責務":{"HNetArchTest":"hnet の区切り・形・因果性・学習・保存と読込・生成を試験する"}}
class HNetArchTest(unittest.TestCase):
    def _model(self, seed=0):
        # {"責務":{"_model":"試験用の小さな hnet を作る（乱数の種を固定する）"},"引数":{"seed":"乱数の種"},"戻り値":{"model":"HNetLM"}}
        torch.manual_seed(seed)
        return hnet_arch.HNetLM(16, 2, 2, 256)

    def test_boundary_rule_groups_after_delimiters(self):
        # {"責務":{"test_boundary_rule_groups_after_delimiters":"区切り文字の直後で新しいまとまりが始まることを確かめる"}}
        x = torch.tensor([list(b"ab cd.")], dtype=torch.long)
        cid = hnet_arch.boundary_chunk_ids(x)
        self.assertEqual(cid[0].tolist(), [0, 0, 0, 1, 1, 1])

    def test_forward_shape_and_length_independence(self):
        # {"責務":{"test_forward_shape_and_length_independence":"出力が（batch, T, vocab）になり、長さの違う系列でも動く"}}
        m = self._model().eval()
        with torch.no_grad():
            self.assertEqual(tuple(m(torch.randint(0, 256, (2, 7))).shape), (2, 7, 256))
            self.assertEqual(tuple(m(torch.randint(0, 256, (1, 40))).shape), (1, 40, 256))
            self.assertEqual(tuple(m(torch.randint(0, 256, (1, 1))).shape), (1, 1, 256))

    def test_causal_future_bytes_do_not_change_past(self):
        # {"責務":{"test_causal_future_bytes_do_not_change_past":"後ろのバイトを変えても、前の位置の出力は変わらない。変わるのは後ろの位置だけ"}}
        m = self._model().eval()
        a = torch.tensor([list(b"hello there. this is a test")], dtype=torch.long)
        b = a.clone()
        b[0, 12:] = (b[0, 12:] + 7) % 256
        with torch.no_grad():
            self.assertTrue(torch.allclose(m(a)[:, :12], m(b)[:, :12], atol=1e-5))
            self.assertFalse(torch.allclose(m(a)[:, 12:], m(b)[:, 12:], atol=1e-5))

    def test_one_train_step_moves_weights_and_loss_is_finite(self):
        # {"責務":{"test_one_train_step_moves_weights_and_loss_is_finite":"1 ステップの学習で、重みが動き、損失が有限になる"}}
        m = self._model().train()
        before = {k: v.detach().clone() for k, v in m.named_parameters()}
        opt = torch.optim.AdamW(m.parameters(), lr=1e-2)
        x = torch.randint(0, 256, (2, 12))
        logits = m(x[:, :-1])
        loss = F.cross_entropy(logits.reshape(-1, 256), x[:, 1:].reshape(-1))
        self.assertTrue(torch.isfinite(loss).item())
        loss.backward()
        opt.step()
        moved = [k for k, v in m.named_parameters() if not torch.equal(v.detach(), before[k])]
        self.assertTrue(len(moved) > 0)
        self.assertIn("head.weight", moved)

    def test_save_and_load_give_same_output(self):
        # {"責務":{"test_save_and_load_give_same_output":"重みを保存して読み直すと、同じ入力で出力が一致する"}}
        m = self._model().eval()
        x = torch.randint(0, 256, (2, 9))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "model.pt"
            torch.save(m.state_dict(), path)
            loaded = hnet_arch.HNetLM(16, 2, 2, 256)
            loaded.load_state_dict(torch.load(path, weights_only=True))
            loaded.eval()
        with torch.no_grad():
            self.assertTrue(torch.allclose(m(x), loaded(x), atol=1e-6))

    def test_generate_length(self):
        # {"責務":{"test_generate_length":"生成の出力の長さが、プロンプトの長さと n_new の和になる"}}
        m = self._model().eval()
        prompt = torch.tensor([list(b"the cat")], dtype=torch.long)
        self.assertEqual(tuple(m.generate(prompt, 6).shape), (1, 13))
        self.assertEqual(tuple(m.generate(prompt, 0).shape), (1, 7))
        self.assertTrue(torch.equal(m.generate(prompt, 3)[:, :7], prompt))

    def test_invalid_arguments_raise(self):
        # {"責務":{"test_invalid_arguments_raise":"不正な引数で ValueError が出る"}}
        with self.assertRaises(ValueError):
            hnet_arch.HNetLM(16, 0, 2, 256)
        with self.assertRaises(ValueError):
            hnet_arch.HNetLM(16, 2, 2, 128)
        with self.assertRaises(ValueError):
            hnet_arch.HNetLM(15, 2, 2, 256)


if __name__ == "__main__":
    unittest.main()
