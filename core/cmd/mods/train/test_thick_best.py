#!/usr/bin/env python3
# 分厚い検証を最良の判定へ接続する（U718）の試験。
# {"責務":{"ThickBestTest":"thick_best が既定で無効、有効時は報告を使い、報告が無い時は従来どおりであることを確かめる"},
#  "処理":["save_periodic_checkpoint に偽の thick を渡し、losses の記録を比べる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

CFG = {"checkpoint_keep_best": True, "checkpoint_keep_last": 5, "checkpoint_max_bytes": 0, "checkpoint_min_free_bytes": 0}


# {"責務":{"run_save":"1 回の定期保存を行い、losses を返す"},"引数":{"report":"thick が返す報告（None は報告なし）","thick_best":"最良への接続","use_thick":"thick を渡すか"},"戻り値":"保存後の losses"}
def run_save(report, thick_best, use_thick=True):
    model = torch.nn.Linear(2, 2)
    opt = torch.optim.SGD(model.parameters(), lr=0.1)
    losses = {}
    with tempfile.TemporaryDirectory() as d:
        trainer.emit = lambda k, p=None: None
        trainer.save_periodic_checkpoint(d, str(Path(d) / "checkpoint.pt"), CFG, losses, [], model, opt, 2,
                                         [{"loss": 1.0}], torch.Generator(), "sig", {}, valid_loss=1.2,
                                         thick=(lambda s, v: report) if use_thick else None, thick_best=thick_best)
    return losses


class ThickBestTest(unittest.TestCase):
    # {"責務":{"test_default_unchanged":"既定（無効）では不合格の報告があっても従来の損失が残る"},"引数":[],"戻り値":[]}
    def test_default_unchanged(self):
        bad = {"pass": False, "reasons": ["x"]}
        self.assertEqual(run_save(bad, False), {2: 1.2})

    # {"責務":{"test_enabled_uses_report":"有効で不合格の時は最良の候補から外れ、合格なら従来どおり"},"引数":[],"戻り値":[]}
    def test_enabled_uses_report(self):
        self.assertEqual(run_save({"pass": False, "reasons": ["x"]}, True)[2], float("inf"))
        self.assertEqual(run_save({"pass": True, "reasons": []}, True), {2: 1.2})

    # {"責務":{"test_no_report_falls_back":"報告が無い（None）か thick が無い時は、有効でも従来どおり"},"引数":[],"戻り値":[]}
    def test_no_report_falls_back(self):
        self.assertEqual(run_save(None, True), {2: 1.2})
        self.assertEqual(run_save(None, True, use_thick=False), {2: 1.2})


if __name__ == "__main__":
    unittest.main()
