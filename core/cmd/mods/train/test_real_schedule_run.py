#!/usr/bin/env python3
# 小さな CPU 学習の実走の試験（V4102）。時間帯の停止と保持数の上限が、実際の学習で動くことを確かめる。
# {"責務":{"RealScheduleRunTest":"最小プリセットで実際に学習し、時間帯の停止・途中保存・保持数 1 の挙動を確かめる"},
#  "処理":["パラメータ数が最小のプリセットを選ぶ","偽の時計で step 6 の前に時間帯の外にする","paused_by_gate・checkpoint・世代 1 つを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"tempfile の一時フォルダだけに書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkpoint_retention  # noqa: E402
import presets  # noqa: E402
import trainer  # noqa: E402


# {"責務":{"smallest_preset":"PRESETS のうちパラメータ数が最小の設定を返す"},
#  "処理":["各プリセットの設定を trainer.settings で検査する","モデルを作りパラメータ数を数える","最小のものを選ぶ"],
#  "引数":[],"戻り値":{"settings":"最小のプリセットの settings 辞書（コピー）","id":"プリセットの id"},
#  "副作用":{"なし":"モデルは数えるだけで捨てる"},"エラー":{}}
def smallest_preset():
    best = None
    for p in presets.PRESETS:
        cfg = trainer.settings({"recipe": {"id": p["id"], "settings": p["settings"]}})
        n = sum(x.numel() for x in trainer.make_model(cfg).parameters())
        if best is None or n < best[0]:
            best = (n, p)
    return dict(best[1]["settings"]), best[1]["id"]


class RealScheduleRunTest(unittest.TestCase):
    # {"責務":{"RealScheduleRunTest":"実走の試験"},"処理":["1 件の試験で学習を行う"],"引数":[],"戻り値":[],"副作用":{}}

    def test_gate_pause_and_retention_limit_one(self):
        settings, pid = smallest_preset()
        steps = 6
        settings.update({"steps": steps, "context": 8, "batch_size": 4, "device": "cpu", "seed": 0,
                         "log_every": 1, "checkpoint_every": 1, "keep_checkpoints": 1,
                         "checkpoint_keep_last": 1, "checkpoint_keep_best": False,
                         "run_window": {"start": 22, "end": 6}})
        with tempfile.TemporaryDirectory() as root:
            data = os.path.join(root, "data.txt")
            Path(data).write_text("the cat sat on the mat. " * 40, encoding="utf-8")
            out = os.path.join(root, "out")
            calls = []

            def fake_clock():
                calls.append(1)
                return 23 if len(calls) <= steps - 1 else 12  # 最後の step の前（6 回目）で時間帯の外になる

            orig = trainer.read_gate_hour
            trainer.read_gate_hour = fake_clock
            try:
                res = trainer.train(dict(settings, dataset=data, out_dir=out))
            finally:
                trainer.read_gate_hour = orig
            self.assertTrue(res["paused_by_gate"], pid)
            self.assertEqual(res["paused_step"], steps - 1)
            self.assertTrue(os.path.isfile(res["checkpoint"]))
            self.assertFalse(os.path.exists(os.path.join(out, "model.pt")))
            gens = checkpoint_retention.list_generations(out)
            self.assertEqual([g[0] for g in gens], [steps - 1])  # 保持数 1 は最新の世代だけ


if __name__ == "__main__":
    unittest.main()
