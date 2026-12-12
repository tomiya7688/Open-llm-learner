# MoE 層（moe.py）と trainer の arch=moe の試験（U545）。
import unittest

import torch

import moe
import trainer

SPEC = {"target_total_parameters": 400000, "target_active_parameters": 150000}


# {"責務":{"MoeTest":"計画（総数と有効数）、router・top-k、入力拒否、trainer との接続を確かめる"}}
class MoeTest(unittest.TestCase):
    # {"責務":{"plan_of":"試験用の次元で計画を立てる"},"戻り値":{"p":"計画の辞書"}}
    def plan_of(self, spec=SPEC):
        return moe.plan(spec, 32, 2, 4, None, 256)

    # {"責務":{"test_active_less_than_total":"有効数が総数より小さく、目標に近いことを確かめる"}}
    def test_active_less_than_total(self):
        p = self.plan_of()
        self.assertLess(p["active"], p["total"])
        self.assertLess(abs(p["active"] - 150000) / 150000, 0.1)
        self.assertLess(abs(p["total"] - 400000) / 400000, 0.1)
        self.assertGreater(p["experts"], p["top_k"])

    # {"責務":{"test_counts_match_model":"計画の数がモデルの実パラメータ数と一致する（有効数は総数から未選択 expert を引いた値）"}}
    def test_counts_match_model(self):
        m = moe.build(trainer, dict(trainer.DEFAULTS, d_model=32, n_layer=2, n_head=4, moe=SPEC), 256)
        real = sum(x.numel() for x in m.parameters())
        self.assertEqual(real, m.plan["total"])
        one = 3 * 32 * m.plan["expert_hidden"]
        skipped = 2 * (m.plan["experts"] - m.plan["top_k"]) * one
        self.assertEqual(real - skipped, m.plan["active"])

    # {"責務":{"test_topk_and_normalized":"top-k の選択数が k で、router の確率と重みの各行の合計が 1"}}
    def test_topk_and_normalized(self):
        torch.manual_seed(0)
        f = moe.MoeFFN(16, 6, 3, 8)
        probs, idx, w = f.route(torch.randn(10, 16))
        self.assertEqual(tuple(idx.shape), (10, 3))
        self.assertTrue(torch.allclose(probs.sum(-1), torch.ones(10), atol=1e-5))
        self.assertTrue(torch.allclose(w.sum(-1), torch.ones(10), atol=1e-5))
        self.assertTrue(all(len(set(r.tolist())) == 3 for r in idx))  # 重複なく k 個

    # {"責務":{"test_forward_and_aux":"順伝播の形、勾配、負荷損失が有限で、共有 expert つきでも動く"}}
    def test_forward_and_aux(self):
        torch.manual_seed(0)
        f = moe.MoeFFN(16, 4, 2, 8, shared=1)
        y = f(torch.randn(2, 5, 16))
        self.assertEqual(tuple(y.shape), (2, 5, 16))
        self.assertTrue(torch.isfinite(f.aux))
        y.sum().backward()
        self.assertIsNotNone(f.router.weight.grad)

    # {"責務":{"test_top1_equals_selected_expert":"k=1 なら出力は選ばれた expert の出力と一致する"}}
    def test_top1_equals_selected_expert(self):
        torch.manual_seed(1)
        f = moe.MoeFFN(8, 3, 1, 4)
        x = torch.randn(1, 4, 8)
        _, idx, _ = f.route(x.reshape(-1, 8))
        y = f(x).reshape(4, 8)
        for i in range(4):
            self.assertTrue(torch.allclose(y[i], f.experts[idx[i, 0]](x.reshape(4, 8)[i:i + 1])[0], atol=1e-5))

    # {"責務":{"test_rejects":"空の experts、k>experts、不足・矛盾・未知の指定を拒否する"}}
    def test_rejects(self):
        for args in ((0, 1, 4), (3, 4, 4), (3, 0, 4), (3, 1, 0)):
            with self.assertRaises(ValueError):
                moe.MoeFFN(8, *args)
        bad = [{}, {"experts": 2}, {"target_total_parameters": 10}, {"target_total_parameters": 10, "target_active_parameters": 10},
               {"experts": 2, "expert_hidden": 4, "top_k": 3}, {"experts": 0, "expert_hidden": 4}, {"experts": 2, "expert_hidden": 4, "x": 1},
               {"experts": True, "expert_hidden": 4}, "x"]
        for spec in bad:
            with self.assertRaises(ValueError, msg=str(spec)):
                moe.check_spec(spec)
        with self.assertRaises(ValueError):  # 有効数が固定部分以下
            moe.plan({"target_total_parameters": 10**6, "target_active_parameters": 1000}, 32, 2, 4, None, 256)

    # {"責務":{"test_trainer_arch":"trainer の arch=moe で設定の検査とモデル作成ができ、moe の指定漏れは拒否される"}}
    def test_trainer_arch(self):
        cfg = trainer.settings({"arch": "moe", "d_model": 32, "n_layer": 2, "n_head": 4, "moe": SPEC})
        model = trainer.make_model(cfg)
        out = model(torch.zeros(1, 6, dtype=torch.long))
        self.assertEqual(out.shape[:2], (1, 6))
        with self.assertRaises(trainer.InputError):
            trainer.settings({"arch": "moe"})
        with self.assertRaises(trainer.InputError):
            trainer.settings({"arch": "llama", "moe": SPEC})
        with self.assertRaises(trainer.InputError):
            trainer.settings({"arch": "moe", "moe": {"experts": 2, "expert_hidden": 4, "top_k": 3}})

    # {"責務":{"test_step_matches_forward":"キャッシュつきの一位置ずつの計算が forward と一致する"}}
    def test_step_matches_forward(self):
        torch.manual_seed(0)
        cfg = trainer.settings({"arch": "moe", "d_model": 32, "n_layer": 2, "n_head": 4, "moe": SPEC})
        m = trainer.make_model(cfg).eval()
        x = torch.randint(0, 256, (1, 5))
        with torch.no_grad():
            full = m(x)
            caches = [None] * len(m.blocks)
            for i in range(5):
                logits, caches = m.step(x[:, i:i + 1], i, caches)
            self.assertTrue(torch.allclose(logits, full[:, -1], atol=1e-4))


if __name__ == "__main__":
    unittest.main()
