#!/usr/bin/env python3
# 退避の順（U503）の試験。順を決める純粋関数、hook への適用の失敗、退避先からの再開を確かめる。
# {"責務":{"SpillOrderTest":"順が設計どおり（最適化の状態、データ、重み・勾配）で、失敗は SpillError になり、退避先の成果物から再開できることを確かめる"},
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import torch  # noqa: E402
import spill  # noqa: E402
import trainer  # noqa: E402

PARTS = {"optimizer": 800, "data": 100, "weights_grads": 800, "activations": 300}  # 合計 2000
CFG = {"checkpoint_keep_best": True, "checkpoint_min_free_bytes": 0, "checkpoint_keep_last": 3, "checkpoint_max_bytes": 0}


class SpillOrderTest(unittest.TestCase):
    def test_fits_means_no_spill(self):
        # {"責務":{"test_fits_means_no_spill":"入る時は退避しない"}}
        p = spill.plan_spill_order(PARTS, 10000)
        self.assertEqual(p["order"], [])
        self.assertTrue(p["fits"])

    def test_unreadable_resource_does_not_stop(self):
        # {"責務":{"test_unreadable_resource_does_not_stop":"資源が読めない時は退避なしで通す"}}
        self.assertEqual(spill.plan_spill_order(PARTS, None)["order"], [])

    def test_optimizer_first_then_stop(self):
        # {"責務":{"test_optimizer_first_then_stop":"最適化の状態だけで入れば、データと重みは退避しない"}}
        p = spill.plan_spill_order(PARTS, 1500, margin=1.0)  # 2000 - 800 = 1200 <= 1500
        self.assertEqual(p["order"], ["optimizer"])
        self.assertTrue(p["fits"])

    def test_data_second(self):
        # {"責務":{"test_data_second":"最適化の状態でも入らない時、次はデータ"}}
        p = spill.plan_spill_order(PARTS, 1100, margin=1.0)  # 1200 > 1100、1100 <= 1100
        self.assertEqual(p["order"], ["optimizer", "data"])

    def test_weights_last_and_recompute(self):
        # {"責務":{"test_weights_last_and_recompute":"重み・勾配は最後で、全部でも入らない時は再計算の印を付け、活性化は退避しない"}}
        p = spill.plan_spill_order(PARTS, 200, margin=1.0)
        self.assertEqual(p["order"], ["optimizer", "data", "weights_grads"])
        self.assertFalse(p["fits"])
        self.assertTrue(p["recompute"])
        self.assertNotIn("activations", p["order"])

    def test_pure_same_input_same_result(self):
        # {"責務":{"test_pure_same_input_same_result":"同じ入力は同じ結果で、入力を変えない"}}
        parts = dict(PARTS)
        self.assertEqual(spill.plan_spill_order(parts, 1100, 1.0), spill.plan_spill_order(parts, 1100, 1.0))
        self.assertEqual(parts, PARTS)

    def test_parts_sum_matches_estimate(self):
        # {"責務":{"test_parts_sum_matches_estimate":"対象ごとの合計が概算の必要量と一致する"}}
        cfg = {"arch": "gpt", "d_model": 32, "n_layer": 2, "vocab_merges": 16, "batch_size": 4, "context": 16}
        import hardware
        self.assertEqual(sum(spill.spill_parts(cfg).values()), hardware.estimate_train_bytes(cfg))


class ApplyOrderTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダと hook を用意する"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.out = os.path.join(self._tmp.name, "out")
        self.alt = os.path.join(self._tmp.name, "alt")
        os.makedirs(self.out)
        os.makedirs(self.alt)

    def tearDown(self):
        self._tmp.cleanup()

    def test_no_spill_dir_raises(self):
        # {"責務":{"test_no_spill_dir_raises":"退避が要るのに退避先が無ければ SpillError"}}
        hook = spill.CapacityHook({}, self.out)
        with self.assertRaises(spill.SpillError):
            spill.apply_order(hook, spill.plan_spill_order(PARTS, 1500, 1.0), PARTS)

    def test_over_limit_raises(self):
        # {"責務":{"test_over_limit_raises":"順の合計が上限を超えれば SpillError"}}
        hook = spill.CapacityHook({"spill_dir": self.alt, "spill_limit_bytes": 100}, self.out)
        with self.assertRaises(spill.SpillError):
            spill.apply_order(hook, spill.plan_spill_order(PARTS, 1500, 1.0), PARTS)

    def test_weights_needed_raises(self):
        # {"責務":{"test_weights_needed_raises":"重み・勾配の退避が要る時は未実装として止める"}}
        hook = spill.CapacityHook({"spill_dir": self.alt, "spill_limit_bytes": 10 ** 6}, self.out)
        with self.assertRaises(spill.SpillError):
            spill.apply_order(hook, spill.plan_spill_order(PARTS, 200, 1.0), PARTS)

    def test_applies_optimizer(self):
        # {"責務":{"test_applies_optimizer":"収まる時は順を記録し、最適化の状態の分を見込む"}}
        hook = spill.CapacityHook({"spill_dir": self.alt, "spill_limit_bytes": 10 ** 6}, self.out)
        got = spill.apply_order(hook, spill.plan_spill_order(PARTS, 1500, 1.0), PARTS)
        self.assertEqual(got, ["optimizer"])
        self.assertEqual(hook.reserved["optimizer"], 800)

    def test_resume_from_spilled_checkpoint(self):
        # {"責務":{"test_resume_from_spilled_checkpoint":"退避先に書いた世代から checkpoint.pt 経由で重み・最適化の状態・step を読み戻せる"}}
        hook = spill.CapacityHook({"spill_dir": self.alt, "spill_limit_bytes": 10 ** 7}, self.out)
        model = torch.nn.Linear(2, 2)
        opt = torch.optim.Adam(model.parameters(), lr=0.1)
        model(torch.ones(1, 2)).sum().backward()
        opt.step()
        ckpt = os.path.join(self.out, "checkpoint.pt")
        with mock.patch.object(trainer, "emit", lambda n, d: None):
            ok = trainer.save_periodic_checkpoint(self.out, ckpt, CFG, {}, [], model, opt, 7,
                                                  [{"loss": 1.0}], torch.Generator(), "sig", None, hook=hook)
        self.assertTrue(ok)
        self.assertTrue(any(n.endswith('.pt') for n in os.listdir(hook.area.root)))  # 世代の実体は退避先に書かれる
        loaded = torch.load(ckpt, weights_only=True)
        self.assertEqual(loaded["step"], 7)
        m2 = torch.nn.Linear(2, 2)
        m2.load_state_dict(loaded["model"])
        o2 = torch.optim.Adam(m2.parameters(), lr=0.1)
        o2.load_state_dict(loaded["optim"])
        self.assertTrue(torch.equal(m2.weight, model.weight))


if __name__ == "__main__":
    unittest.main()
