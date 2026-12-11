# 推論の KV キャッシュ（TransformerLM.step）の試験（U270）。一位置ずつの計算が、全体を一度に計算した結果と一致することを確かめる。
# {"責務":{"module":"KV キャッシュの逐次計算が forward と同じロジットになること"}}
import time
import unittest

import torch

import trainer


class KvCacheTest(unittest.TestCase):
    # {"責務":{"test_step_matches_full_forward":"キャッシュを使った逐次計算の各位置のロジットが forward と一致する（U270）"}}
    def test_step_matches_full_forward(self):
        torch.manual_seed(0)
        model = trainer.TransformerLM(d=32, layers=2, heads=4, ctx=64, vocab=40).eval()
        ids = torch.randint(0, 40, (2, 24))
        with torch.no_grad():
            full = model(ids)
            caches = [None] * 2
            for pos in range(ids.size(1)):
                logits, caches = model.step(ids[:, pos:pos + 1], pos, caches)
                self.assertTrue(torch.allclose(logits, full[:, pos], atol=1e-4),
                                f"位置 {pos} が一致しません")

    # {"責務":{"test_cache_is_faster_than_recompute":"長い続きでは、キャッシュの逐次計算が全体の再計算より速い（U270）"}}
    def test_cache_is_faster_than_recompute(self):
        torch.manual_seed(0)
        model = trainer.TransformerLM(d=128, layers=4, heads=4, ctx=256, vocab=64).eval()
        ids = torch.randint(0, 64, (1, 200))
        with torch.no_grad():
            t = time.time()
            for n in range(1, 201):
                model(ids[:, :n])
            recompute = time.time() - t
            t = time.time()
            caches = [None] * 4
            for pos in range(200):
                _, caches = model.step(ids[:, pos:pos + 1], pos, caches)
            cached = time.time() - t
        self.assertLess(cached, recompute)


    # {"責務":{"test_sampling_with_cache_matches_recompute":"貪欲な生成（temperature 0）で、キャッシュの生成と再計算の生成が同じ続きになる（文脈を超える長さも含む）（U270）"}}
    def test_sampling_with_cache_matches_recompute(self):
        torch.manual_seed(0)
        model = trainer.TransformerLM(d=32, layers=2, heads=4, ctx=16, vocab=30).eval()

        class Plain(torch.nn.Module):
            # {"責務":{"forward":"キャッシュを持たない再計算の経路として、同じモデルを呼ぶ"}}
            def __init__(self, inner):
                super().__init__()
                self.inner = inner

            def forward(self, x):
                return self.inner(x)

        prompt = [3, 7, 1, 9]
        cached = list(trainer._sample_ids(model, prompt, 16, 30, 0, torch.Generator().manual_seed(0), torch.device("cpu")))
        plain = list(trainer._sample_ids(Plain(model), prompt, 16, 30, 0, torch.Generator().manual_seed(0), torch.device("cpu")))
        self.assertEqual(cached, plain)


# {"責務":{"KvCacheLlamaHybridTest":"llama（GQA を含む）と hybrid の逐次計算・生成が、全体の再計算と一致することを確かめる（U511）"}}
class KvCacheLlamaHybridTest(unittest.TestCase):
    # {"責務":{"_models":"小さな llama（多頭・GQA）と hybrid（3 層・GQA）を作る"},"戻り値":"（名前, モデル）の列"}
    def _models(self):
        torch.manual_seed(1)
        return [("llama", trainer.LlamaLM(d=32, layers=2, heads=4, vocab=40).eval()),
                ("llama-gqa", trainer.LlamaLM(d=32, layers=2, heads=4, vocab=40, kv_heads=2).eval()),
                ("hybrid", trainer.HybridLM(d=32, layers=3, heads=4, vocab=40, kv_heads=2).eval())]

    # {"責務":{"test_step_matches_full_forward":"各位置のキャッシュ付きロジットが forward と一致する"}}
    def test_step_matches_full_forward(self):
        for name, model in self._models():
            ids = torch.randint(0, 40, (2, 20))
            with torch.no_grad():
                full = model(ids)
                caches = [None] * len(model.blocks)
                for pos in range(ids.size(1)):
                    logits, caches = model.step(ids[:, pos:pos + 1], pos, caches)
                    self.assertTrue(torch.allclose(logits, full[:, pos], atol=1e-4), f"{name} の位置 {pos} が一致しません")

    # {"責務":{"test_sampling_matches_recompute":"貪欲な生成で、キャッシュと再計算が同じ続きになる（文脈を超える長さも含む）"}}
    def test_sampling_matches_recompute(self):
        class Plain(torch.nn.Module):
            # {"責務":{"forward":"キャッシュを持たない再計算の経路として、同じモデルを呼ぶ"}}
            def __init__(self, inner):
                super().__init__()
                self.inner = inner

            def forward(self, x):
                return self.inner(x)

        dev = torch.device("cpu")
        for name, model in self._models():
            # 文脈内だけの生成は完全に一致する。文脈を超える所は両者とも再計算に切り替わる
            for ctx, n in ((64, 20), (12, 24)):
                cached = list(trainer._sample_ids(model, [3, 7, 1], ctx, n, 0, torch.Generator().manual_seed(0), dev))
                plain = list(trainer._sample_ids(Plain(model), [3, 7, 1], ctx, n, 0, torch.Generator().manual_seed(0), dev))
                self.assertEqual(cached, plain, f"{name} ctx={ctx}")


if __name__ == "__main__":
    unittest.main()
