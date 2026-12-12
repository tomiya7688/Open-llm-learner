#!/usr/bin/env python3
# make_weights_offloader の拒否理由の試験（U724）。旧 spill の拒否（apply_order の既定）とも区別する。
# {"責務":{"RecycleWeightsRejectTest":"退避先が無い時は WeightsOffloadError で理由付き、上限超過は SpillError 系、無効なら None を返し、apply_order の既定の拒否とは別の文言であることを確かめる"},
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import torch  # noqa: E402
import spill  # noqa: E402
import weights_offload  # noqa: E402


class _NoAreaHook:
    # {"責務":{"_NoAreaHook":"退避先が使えない CapacityHook の代わり（area が None）"},"フィールド":{"area":"None"}}
    area = None


class RecycleWeightsRejectTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"小さなモデルと一時フォルダを作る"},"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダを作る"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        self.model = torch.nn.Linear(4, 4)
        self.model(torch.randn(2, 4)).sum().backward()

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_enabled_without_area_rejected_with_reason(self):
        # {"責務":{"test_enabled_without_area_rejected_with_reason":"有効で退避先が無い（hook が None・area が None）と WeightsOffloadError になり、理由が文言に入る"}}
        for hook in (None, _NoAreaHook()):
            with self.assertRaises(weights_offload.WeightsOffloadError) as cm:
                weights_offload.make_weights_offloader(True, hook, self.model)
            self.assertIn("退避先", str(cm.exception))
            self.assertIn("spill_dir", str(cm.exception))

    def test_limit_exceeded_rejected_as_spill_error(self):
        # {"責務":{"test_limit_exceeded_rejected_as_spill_error":"退避先の上限を超える時、offload が SpillError 系で拒否し、メモリの値は残る"}}
        with spill.SpillArea(self.root, 16) as area:
            off = weights_offload.make_weights_offloader(True, type("H", (), {"area": area})(), self.model)
            before = [p.detach().clone() for p in self.model.parameters()]
            with self.assertRaises(spill.SpillError) as cm:
                off.offload()
            self.assertIsInstance(cm.exception, weights_offload.WeightsOffloadError)
            self.assertIn("退避", str(cm.exception))
            self.assertFalse(off.offloaded)
            for p, w in zip(self.model.parameters(), before):
                self.assertTrue(torch.equal(p.detach(), w))
                self.assertIsNotNone(p.grad)

    def test_disabled_returns_none(self):
        # {"責務":{"test_disabled_returns_none":"無効なら、退避先が無くても拒否せず None を返す"}}
        self.assertIsNone(weights_offload.make_weights_offloader(False, None, self.model))
        self.assertIsNone(weights_offload.make_weights_offloader(False, _NoAreaHook(), self.model))

    def test_distinct_from_apply_order_default_rejection(self):
        # {"責務":{"test_distinct_from_apply_order_default_rejection":"apply_order の既定（weights_ok なし）の拒否は SpillError で weights_offload: true を案内し、make_weights_offloader の拒否は WeightsOffloadError で退避先を案内する"}}
        plan = {"order": ["optimizer", "data", "weights_grads"], "spill_bytes": 8, "fits": True}
        with spill.SpillArea(self.root, 1 << 20) as area:
            hook = type("H", (), {"area": area, "plan": None, "reserved": {}})()
            with self.assertRaises(spill.SpillError) as old:
                spill.apply_order(hook, plan, {"optimizer": 4})
            self.assertNotIsInstance(old.exception, weights_offload.WeightsOffloadError)
            self.assertIn("weights_offload: true", str(old.exception))
        with self.assertRaises(weights_offload.WeightsOffloadError) as new:
            weights_offload.make_weights_offloader(True, None, self.model)
        self.assertNotIn("最適化の状態とデータ", str(new.exception))
        self.assertIn("退避先", str(new.exception))


if __name__ == "__main__":
    unittest.main()
