#!/usr/bin/env python3
# 最良の世代を検証の損失で決める（U548）の試験。
# {"責務":{"BestByValidationTest":"定期保存の最良が検証の損失で決まり、patience が 0 でも検証を測ることを確かめる"},
#  "処理":["save_periodic_checkpoint に valid_loss を渡して losses を見る","小さな学習で patience 0 のまま検証が測られることを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkpoint_retention as cr  # noqa: E402
import trainer  # noqa: E402

CFG = {"checkpoint_keep_best": True, "checkpoint_keep_last": 5, "checkpoint_max_bytes": 0, "checkpoint_min_free_bytes": 0}
BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "seed": 0, "device": "cpu", "steps": 6, "checkpoint_every": 2, "patience": 0}


class BestByValidationTest(unittest.TestCase):
    # {"責務":{"BestByValidationTest":"検証の損失による最良の判定を確かめる"},"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダと小さなモデルを作る"},"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 60, encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def _save(self, losses, step, curve_loss, valid_loss):
        # {"責務":{"_save":"小さなモデルで定期保存を 1 回行い、losses を更新させる"},"引数":{"losses":"損失の辞書","step":"反復","curve_loss":"学習の損失","valid_loss":"検証の損失か None"},"戻り値":"なし"}
        model = torch.nn.Linear(2, 2)
        opt = torch.optim.SGD(model.parameters(), lr=0.1)
        gen = torch.Generator()
        trainer.save_periodic_checkpoint(str(self.root), str(self.root / "checkpoint.pt"), CFG, losses, [], model, opt,
                                         step, [{"step": step, "loss": curve_loss}], gen, "sig", None,
                                         valid_loss=valid_loss)

    def test_valid_loss_is_recorded(self):
        # 検証の損失を渡すと、学習の損失ではなく検証の損失が記録される
        losses = {}
        self._save(losses, 2, 9.0, 1.5)
        self.assertEqual(losses[2], 1.5)

    def test_fallback_to_train_loss(self):
        # 検証の損失が無い（None）か有限でない時は、従来どおり学習の損失
        losses = {}
        self._save(losses, 2, 9.0, None)
        self._save(losses, 4, 8.0, float("nan"))
        self.assertEqual(losses, {2: 9.0, 4: 8.0})

    def test_best_follows_validation(self):
        # 学習の損失が最小でも、検証の損失が最小の世代が最良として守られる
        losses = {2: 1.0, 4: 3.0, 6: 2.0}  # 検証の損失（step 2 が最良）
        self.assertEqual(cr.protected_steps([2, 4, 6], losses, True), {2, 6})

    def test_train_measures_validation_without_patience(self):
        # patience 0 でも、定期保存のたびに検証を測って最良の判定に使う
        calls = []
        real = trainer.evaluate_loss

        def spy(*a, **k):
            # {"責務":{"spy":"evaluate_loss の呼び出しを数えて本物へ渡す"},"引数":{"a":"位置引数","k":"名前つき引数"},"戻り値":{"loss":"本物の損失"}}
            v = real(*a, **k)
            calls.append(v)
            return v

        with mock.patch.object(trainer, "evaluate_loss", spy):
            res = trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(self.root / "out")})
        self.assertFalse(res["stopped_early"])
        self.assertGreaterEqual(len(calls), 3)  # 保存 2 回（step 2・4）と最終の検証


if __name__ == "__main__":
    unittest.main()
