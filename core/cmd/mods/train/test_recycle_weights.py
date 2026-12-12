#!/usr/bin/env python3
# 重み・勾配の退避の接続（U722）の試験。小さなモデルを CPU で数反復だけ学習する。
# {"責務":{"RecycleWeightsTest":"既定で従来どおり動き、有効で退避・読み戻しをしても損失が一致し、退避先が無ければ拒否し、掃除が別の学習の退避を消さないことを確かめる"},
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import torch  # noqa: E402
import spill  # noqa: E402
import trainer  # noqa: E402
import weights_offload  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "method": "adamw", "log_every": 1, "steps": 5}


# {"責務":{"_run"},"処理":["データを書き、小さな学習を 1 回走らせる"],"引数":{"root":"フォルダ","out":"保存先の名前","extra":"追加の要求"},
#  "戻り値":{"curve":"（結果, 結果の辞書）"}}
def _run(root, out, **extra):
    data = os.path.join(root, "data.txt")
    with open(data, "w", encoding="utf-8") as f:
        f.write("abcabcabc hello world " * 40)
    result = trainer.train(dict(BASE, dataset=data, out_dir=os.path.join(root, out), **extra))
    return result


class RecycleWeightsTest(unittest.TestCase):
    def test_default_disabled_does_not_touch_spill(self):
        # {"責務":{"test_default_disabled_does_not_touch_spill":"既定（無効）では退避せず、従来どおり最後まで動く"}}
        with tempfile.TemporaryDirectory() as root:
            r = _run(root, "a")
            self.assertEqual(r["steps"], 5)
            self.assertEqual(os.listdir(root).count("spill"), 0)

    def test_enabled_matches_disabled_loss(self):
        # {"責務":{"test_enabled_matches_disabled_loss":"有効で退避・読み戻しをしても損失の曲線が無効時と一致する"}}
        with tempfile.TemporaryDirectory() as root:
            base = _run(root, "a")
            sp = os.path.join(root, "sp")
            os.mkdir(sp)
            seen = []
            orig = weights_offload.WeightsOffloader.offload

            def spy(self):
                n = orig(self)
                seen.append((n, self.offloaded, sum(p.numel() for p in self.params)))
                return n
            weights_offload.WeightsOffloader.offload = spy
            try:
                on = _run(root, "b", spill_dir=sp, spill_limit_bytes=1 << 28, weights_offload=True)
            finally:
                weights_offload.WeightsOffloader.offload = orig
            self.assertEqual(len(seen), 4)  # 最後の反復の後は退避しない
            self.assertTrue(all(s[0] > 0 and s[1] and s[2] == 0 for s in seen))  # 退避中は値がメモリに無い
            self.assertEqual(base["valid_loss"], on["valid_loss"])  # 更新後の重みまで一致していれば、検証の損失も一致する

    def test_missing_spill_dir_rejected(self):
        # {"責務":{"test_missing_spill_dir_rejected":"退避先が無いまま有効にすると、理由付きで止める"}}
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(BaseException) as cm:
                _run(root, "c", weights_offload=True)
            self.assertIn("weights_offload", str(cm.exception))

    def test_limit_too_small_rejected(self):
        # {"責務":{"test_limit_too_small_rejected":"容量が足りない時は SpillError 由来の理由付きで止める"}}
        with tempfile.TemporaryDirectory() as root:
            sp = os.path.join(root, "sp")
            os.mkdir(sp)
            with self.assertRaises(BaseException) as cm:
                _run(root, "d", spill_dir=sp, spill_limit_bytes=64, weights_offload=True)
            self.assertIn("退避", str(cm.exception))

    def test_offload_restore_roundtrip(self):
        # {"責務":{"test_offload_restore_roundtrip":"重みと勾配が退避後の読み戻しで同じ値に戻る"}}
        with tempfile.TemporaryDirectory() as root:
            model = torch.nn.Linear(3, 2)
            model(torch.randn(4, 3)).sum().backward()
            before = [(p.detach().clone(), p.grad.clone()) for p in model.parameters()]
            with spill.SpillArea(root, 1 << 20) as area:
                off = weights_offload.WeightsOffloader(model, area)
                off.offload()
                self.assertTrue(all(p.numel() == 0 and p.grad is None for p in model.parameters()))
                off.restore()
            for p, (w, g) in zip(model.parameters(), before):
                self.assertTrue(torch.equal(p.detach(), w))
                self.assertTrue(torch.equal(p.grad, g))

    def test_cleanup_only_same_owner_other_run(self):
        # {"責務":{"test_cleanup_only_same_owner_other_run":"掃除は同じ学習の別 run だけを消し、今回の run と他の学習の退避は消さない"}}
        with tempfile.TemporaryDirectory() as root:
            mine = spill.owner_of(os.path.join(root, "out1"))
            other = spill.owner_of(os.path.join(root, "out2"))
            old = spill.SpillArea(root, 1000, f"{mine}-old00000")
            old.put("weights-0", b"x")
            cur = spill.SpillArea(root, 1000, f"{mine}-cur00000")
            oth = spill.SpillArea(root, 1000, f"{other}-old00000")
            oth.put("weights-0", b"y")
            os.mkdir(os.path.join(root, "unrelated"))
            removed = spill.cleanup_stale(root, mine, "cur00000")
            self.assertEqual(removed, [f"spill-{mine}-old00000"])
            self.assertFalse(os.path.exists(old.root))
            self.assertTrue(os.path.isdir(cur.root))
            self.assertTrue(os.path.isfile(os.path.join(oth.root, "weights-0")))
            self.assertTrue(os.path.isdir(os.path.join(root, "unrelated")))

    def test_train_cleans_own_stale_only(self):
        # {"責務":{"test_train_cleans_own_stale_only":"学習の開始時に、同じ保存先の古い退避だけが消える"}}
        with tempfile.TemporaryDirectory() as root:
            sp = os.path.join(root, "sp")
            os.mkdir(sp)
            own = spill.owner_of(os.path.join(root, "e"))
            stale = spill.SpillArea(sp, 1000, f"{own}-dead0000")
            foreign = spill.SpillArea(sp, 1000, "ffffffffffff-dead0000")
            _run(root, "e", spill_dir=sp, spill_limit_bytes=1 << 28, weights_offload=True)
            self.assertFalse(os.path.exists(stale.root))
            self.assertTrue(os.path.isdir(foreign.root))


if __name__ == "__main__":
    unittest.main()
