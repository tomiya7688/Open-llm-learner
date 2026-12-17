# tah_model（TAH の言語モデル本体）の試験。標準ライブラリの unittest と torch だけを使い、CPU で動かす。
# 判断: 試験の入力は batch=2、length=8、vocab=11、dim=16、heads=2、head_dim=4、配置 "MMMW MMMG"、window=4 の小さい系列にする（60 秒以内）
# 判断: 更新の試験は Adam（学習率 1e-2）を一回だけ使い、同じ入力で損失が下がることを確かめる
# {"責務":{"module":"TahLM の logits の形・損失の有限性と更新・不正入力の ValueError・パラメータ数を試験する"}}
import unittest

import torch

from tah_model import TahLM


class TahModelTest(unittest.TestCase):
    # {"責務":{"TahModelTest":"TahLM の形・損失・更新・不正入力・パラメータ数を試験する"}}

    # 試験前の準備: 乱数の種を固定し、小さいモデルと入力を作る
    def setUp(self):
        torch.manual_seed(0)
        self.vocab = 11
        self.model = TahLM(vocab=self.vocab, dim=16, heads=2, head_dim=4,
                           pattern="MMMW MMMG", window=4)
        self.ids = torch.randint(0, self.vocab, (2, 8), dtype=torch.long)

    # {"責務":{"test_logits_shape":"logits が (batch, length, vocab) の形になることを試験する"}}
    def test_logits_shape(self):
        logits = self.model(self.ids)
        self.assertEqual(tuple(logits.shape), (2, 8, self.vocab))

    # {"責務":{"test_loss_finite_and_decreases":"損失が有限で、一回の Adam の更新で下がることを試験する"}}
    def test_loss_finite_and_decreases(self):
        optim = torch.optim.Adam(self.model.parameters(), lr=1e-2)
        before = self.model.loss(self.ids)
        self.assertTrue(torch.isfinite(before).item())
        optim.zero_grad()
        before.backward()
        optim.step()
        with torch.no_grad():
            after = self.model.loss(self.ids)
        self.assertTrue(torch.isfinite(after).item())
        self.assertLess(after.item(), before.item())

    # {"責務":{"test_invalid_vocab_and_dims_raise":"vocab・dim・heads・head_dim が不正なとき ValueError になることを試験する"}}
    def test_invalid_vocab_and_dims_raise(self):
        bad_cases = [
            {"vocab": 0}, {"vocab": 2.5}, {"vocab": True},
            {"dim": 0}, {"heads": -1}, {"head_dim": 0},
        ]
        base = {"vocab": 11, "dim": 16, "heads": 2, "head_dim": 4, "pattern": "MMMW MMMG"}
        for bad in bad_cases:
            kwargs = dict(base, **bad)
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    TahLM(**kwargs)

    # {"責務":{"test_invalid_token_ids_raise":"token_ids の値が範囲外、または形・型が不正なとき ValueError になることを試験する"}}
    def test_invalid_token_ids_raise(self):
        too_big = torch.full((2, 8), self.vocab, dtype=torch.long)
        negative = torch.full((2, 8), -1, dtype=torch.long)
        wrong_dtype = torch.zeros((2, 8), dtype=torch.float32)
        wrong_dim = torch.zeros((8,), dtype=torch.long)
        for bad in (too_big, negative, wrong_dtype, wrong_dim):
            with self.subTest(shape=tuple(bad.shape), dtype=str(bad.dtype)):
                with self.assertRaises(ValueError):
                    self.model(bad)
                with self.assertRaises(ValueError):
                    self.model.loss(bad)

    # {"責務":{"test_num_parameters_positive_int":"num_parameters が正の整数を返すことを試験する"}}
    def test_num_parameters_positive_int(self):
        n = self.model.num_parameters()
        self.assertIsInstance(n, int)
        self.assertNotIsInstance(n, bool)
        self.assertGreater(n, 0)


if __name__ == "__main__":
    unittest.main()
