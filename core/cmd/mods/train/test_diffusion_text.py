#!/usr/bin/env python3
# テキスト拡散の最小実装の試験（U921）。損失が有限・生成の長さ・不正な入力の拒否を確かめる。
# {"責務":{"DiffusionTextTest":"学習 1 step と生成の純粋な関数を小さい入力で確かめる"},"引数":[],"戻り値":[],"副作用":"なし（CPU のみ）"}
import sys
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import diffusion_text as dt  # noqa: E402

V = 12


# {"責務":{"make":"小さなモデルと最適化器を作る"},"戻り値":"(model, optimizer)"}
def make():
    torch.manual_seed(0)
    model = dt.TinyDenoiser(V, d_model=16, n_layer=1, n_head=2, context=16)
    return model, torch.optim.Adam(model.parameters(), lr=1e-2)


class DiffusionTextTest(unittest.TestCase):
    def test_loss_finite_and_reproducible(self):
        model, opt = make()
        tokens = torch.randint(0, V, (4, 8), generator=torch.Generator().manual_seed(1))
        loss = dt.train_step(model, opt, tokens, V, torch.Generator().manual_seed(2))
        self.assertTrue(torch.isfinite(torch.tensor(loss)))
        a = dt.mask_tokens(tokens, V, torch.Generator().manual_seed(3))
        b = dt.mask_tokens(tokens, V, torch.Generator().manual_seed(3))
        self.assertTrue(torch.equal(a[0], b[0]))

    def test_mask_has_at_least_one_and_only_masks(self):
        tokens = torch.randint(0, V, (64, 3), generator=torch.Generator().manual_seed(1))
        noisy, masked, t = dt.mask_tokens(tokens, V, torch.Generator().manual_seed(0))
        self.assertTrue(bool(masked.any(dim=1).all()))
        self.assertTrue(bool((noisy[masked] == V).all()))
        self.assertTrue(torch.equal(noisy[~masked], tokens[~masked]))
        self.assertTrue(bool((t > 0).all() and (t <= 1).all()))

    def test_loss_decreases_on_fixed_data(self):
        model, opt = make()
        tokens = torch.arange(8).repeat(8, 1)
        gen = torch.Generator().manual_seed(0)
        first = dt.train_step(model, opt, tokens, V, gen)
        last = first
        for _ in range(60):
            last = dt.train_step(model, opt, tokens, V, gen)
        self.assertLess(last, first)

    def test_generate_length_and_no_mask(self):
        model, _ = make()
        for length, steps in ((8, 1), (8, 3), (8, 8), (1, 1)):
            with self.subTest(length=length, steps=steps):
                ids = dt.generate(model, length, steps, V)
                self.assertEqual(len(ids), length)
                self.assertTrue(all(0 <= i < V for i in ids))
        self.assertEqual(dt.generate(model, 8, 3, V), dt.generate(model, 8, 3, V))

    def test_bad_inputs_rejected(self):
        model, opt = make()
        gen = torch.Generator().manual_seed(0)
        bad = [torch.zeros(0, 4, dtype=torch.long), torch.zeros(4, dtype=torch.long), torch.zeros(2, 4),
               torch.full((2, 4), V, dtype=torch.long), torch.full((2, 4), -1, dtype=torch.long), [[1, 2]]]
        for tokens in bad:
            with self.subTest(tokens=repr(tokens)[:40]):
                with self.assertRaises(ValueError):
                    dt.train_step(model, opt, tokens, V, gen)
        for length, steps, vocab in ((0, 1, V), (4, 0, V), (4, 5, V), (4, 2, 0), (True, 1, V), (4.0, 2, V), (4, -1, V)):
            with self.subTest(length=length, steps=steps, vocab=vocab):
                with self.assertRaises(ValueError):
                    dt.generate(model, length, steps, vocab)


if __name__ == "__main__":
    unittest.main()
