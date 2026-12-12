# 容量の再配分（recycle.py。U525）の試験。判定の純関数、再配分の関数、サイクル全体の accept / rollback を確かめる。
# {"責務":{"RecycleTest":"decide・reinit_freed・run_cycle の振る舞い"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recycle  # noqa: E402
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 32, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "steps": 3}


class DecideTest(unittest.TestCase):
    # {"責務":{"test_decide":"判定の境界（許容内の悪化・新データの改善・非有限）を確かめる"}}
    def test_decide(self):
        self.assertEqual(recycle.decide(1.0, 1.02, 2.0, 1.5)["verdict"], "accept")
        self.assertEqual(recycle.decide(1.0, 1.2, 2.0, 1.5)["verdict"], "rollback")  # 旧データの悪化
        self.assertEqual(recycle.decide(1.0, 1.0, 2.0, 2.0, min_gain=0.1)["verdict"], "rollback")  # 改善なし
        self.assertEqual(recycle.decide(1.0, float("nan"), 2.0, 1.0)["verdict"], "rollback")
        self.assertEqual(recycle.decide(1.0, 1.0, 2.0, 1.0), recycle.decide(1.0, 1.0, 2.0, 1.0))  # 純関数


class ReinitTest(unittest.TestCase):
    # {"責務":{"test_reinit_fills_only_freed":"空いたチャネルの行だけに新しい重みが入り、次の層の列は 0 のまま"}}
    def test_reinit_fills_only_freed(self):
        state = {"blocks.0.linear1.weight": torch.ones(4, 3), "blocks.0.linear1.bias": torch.zeros(4),
                 "blocks.0.linear2.weight": torch.ones(3, 4)}
        state["blocks.0.linear1.weight"][1] = 0
        state["blocks.0.linear2.weight"][:, 1] = 0
        res = recycle.reinit_freed(state, seed=1)
        self.assertEqual(res["reinit_channels"], 1)
        out = res["state"]
        self.assertTrue(bool((out["blocks.0.linear1.weight"][1] != 0).any()))
        self.assertTrue(bool((out["blocks.0.linear2.weight"][:, 1] == 0).all()))
        self.assertTrue(bool((out["blocks.0.linear1.weight"][0] == 1).all()))
        self.assertTrue(bool((state["blocks.0.linear1.weight"][1] == 0).all()))  # 入力は変えない
        self.assertEqual(recycle.reinit_freed(state, seed=1)["state"]["blocks.0.linear1.weight"].tolist(),
                         out["blocks.0.linear1.weight"].tolist())


class MixAndAllocationTest(unittest.TestCase):
    # {"責務":{"test_mix_plan":"配分は決定的で、旧データの割合に従い、不正な入力を拒否する"}}
    def test_mix_plan(self):
        p = recycle.mix_plan(10, 0.5)["plan"]
        self.assertEqual(p, recycle.mix_plan(10, 0.5)["plan"])
        self.assertEqual(p.count("old"), 5)
        self.assertEqual(recycle.mix_plan(4, 0.0)["plan"], ["new"] * 4)
        self.assertEqual(recycle.mix_plan(4, 1.0)["plan"], ["old"] * 4)
        self.assertEqual(recycle.mix_plan(0, 0.5)["plan"], [])
        for steps, ratio in ((-1, 0.5), (True, 0.5), (1.5, 0.5), (recycle.FOCUS_MAX_STEPS + 1, 0.5),
                             (4, -0.1), (4, 1.1), (4, True), (4, "x")):
            with self.assertRaises(ValueError):
                recycle.mix_plan(steps, ratio)

    # {"責務":{"test_reinit_respects_allocation":"割り当てを渡すと、空きの数と割り当て数の小さい方までしか入れない"}}
    def test_reinit_respects_allocation(self):
        w1, w2 = torch.ones(4, 3), torch.ones(3, 4)
        w1[[0, 1]] = 0
        w2[:, [0, 1]] = 0
        state = {"blocks.0.linear1.weight": w1, "blocks.0.linear2.weight": w2}
        self.assertEqual(recycle.reinit_freed(state, 1, allocation={0: 1})["reinit_channels"], 1)
        self.assertEqual(recycle.reinit_freed(state, 1, allocation={0: 9})["reinit_channels"], 2)
        self.assertEqual(recycle.reinit_freed(state, 1, allocation={})["reinit_channels"], 0)
        self.assertEqual(recycle.reinit_freed(state, 1)["reinit_channels"], 2)


class CycleTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダに旧データと新データ、正本を作る"}}
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.old = self.root / "old.txt"
        self.old.write_text("the cat sat on the mat. " * 40, encoding="utf-8")
        self.new = self.root / "new.txt"
        self.new.write_text("a dog ran in the park. " * 40, encoding="utf-8")
        self.src = self.root / "src"
        trainer.train({**BASE, "dataset": str(self.old), "out_dir": str(self.src)})

    def tearDown(self):
        self._tmp.cleanup()

    def _req(self, name, **kw):
        return {"model_dir": str(self.src), "out_dir": str(self.root / name), "dataset": str(self.old),
                "new_dataset": str(self.new), "ratio": 0.5, **kw}

    # {"責務":{"test_accept_keeps_artifact":"許容を広げると accept になり、成果物が残る"}}
    def test_accept_keeps_artifact(self):
        res = recycle.run_cycle(self._req("a", focus_steps=30, max_regression=100.0, min_gain=-100.0))
        self.assertEqual(res["verdict"], "accept")
        self.assertGreater(res["reinit_channels"], 0)
        self.assertTrue((self.root / "a" / "model.pt").is_file())

    # {"責務":{"test_rollback_removes_candidate":"許容を 0 未満にすると rollback になり、派生が消え正本が残る"}}
    def test_rollback_removes_candidate(self):
        res = recycle.run_cycle(self._req("r", focus_steps=2, max_regression=-100.0))
        self.assertEqual(res["verdict"], "rollback")
        self.assertFalse((self.root / "r").exists())
        self.assertTrue((self.src / "model.pt").is_file())

    # {"責務":{"test_rejects_bad_input":"不正な focus_steps と dataset 無しを拒否する"}}
    def test_rejects_bad_input(self):
        for bad in (-1, True, 1.5, recycle.FOCUS_MAX_STEPS + 1):
            with self.assertRaises(ValueError):
                recycle.run_cycle(self._req("x", focus_steps=bad))
        with self.assertRaises(ValueError):
            recycle.run_cycle({"model_dir": str(self.src), "out_dir": str(self.root / "y")})

    # {"責務":{"test_consolidate_returns_finite_losses":"統合学習が有限の損失を返し、同じ種なら同じ結果になる"}}
    def test_consolidate_returns_finite_losses(self):
        model, cfg, merges = trainer.load_model(str(self.src), "cpu")
        req = {"dataset": str(self.old)}
        old_tr, old_va = recycle._tokens(trainer, req, str(self.old), merges, cfg)
        new_tr, new_va = recycle._tokens(trainer, req, str(self.new), merges, cfg)
        res = recycle.consolidate(trainer, model, old_tr, new_tr, old_va, new_va, 4, cfg["context"], cfg["batch_size"], seed=3)
        self.assertEqual(res["steps"], 4)
        self.assertTrue(all(v == v and abs(v) != float("inf") for v in (res["old_loss"], res["new_loss"])))
        model2, _, _ = trainer.load_model(str(self.src), "cpu")
        res2 = recycle.consolidate(trainer, model2, old_tr, new_tr, old_va, new_va, 4, cfg["context"], cfg["batch_size"], seed=3)
        self.assertEqual(res, res2)


if __name__ == "__main__":
    unittest.main()
