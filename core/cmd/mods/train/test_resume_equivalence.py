#!/usr/bin/env python3
# 学習の途中の状態の保存と再開の実走の試験（V4113）。4 反復を通しで行った結果と、2 反復で止めて再開した結果が同じになることを確かめる。
# {"責務":{"ResumeEquivalenceTest":"通しの学習と、停止して再開した学習の損失の曲線を比べる"},
#  "処理":["同じ設定で 4 反復を通しで学習する","2 反復で止め、resume で 4 反復まで続ける","各反復の損失が 1e-6 以内で一致することを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"tempfile の一時フォルダだけに書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

BASE = {"arch": "gru", "d_model": 16, "n_layer": 1, "context": 8, "batch_size": 4, "lr": 0.01, "seed": 0,
        "device": "cpu", "method": "adamw", "log_every": 1}


# {"責務":{"read_curve":"学習の結果の保存先の進みの記録から、反復ごとの損失を読む"},
#  "引数":{"res":"trainer.train の戻り値"},"戻り値":{"losses":"反復数から損失への辞書"},
#  "副作用":{},"エラー":{}}
def read_curve(out):
    return {e["step"]: e["loss"] for e in trainer.read_progress_log(out)}


class ResumeEquivalenceTest(unittest.TestCase):
    # {"責務":{"ResumeEquivalenceTest":"再開の等価性の試験"},"処理":["1 件の試験で比べる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_stop_and_resume_matches_straight_run(self):
        with tempfile.TemporaryDirectory() as root:
            data = os.path.join(root, "data.txt")
            Path(data).write_text("the cat sat on the mat. " * 40, encoding="utf-8")
            full = trainer.train(dict(BASE, dataset=data, out_dir=os.path.join(root, "full"), steps=4))
            part_dir = os.path.join(root, "part")
            # 2 反復で止まる学習。steps=2 の完走ではなく、steps=4 の途中の保存を作るため、4 反復の設定で時計により止める
            calls = []

            def fake_clock():
                calls.append(1)
                return 23 if len(calls) <= 2 else 12  # 3 反復目の前で時間帯の外になる

            orig = trainer.read_gate_hour
            trainer.read_gate_hour = fake_clock
            try:
                first = trainer.train(dict(BASE, dataset=data, out_dir=part_dir, steps=4,
                                           run_window={"start": 22, "end": 6}))
            finally:
                trainer.read_gate_hour = orig
            self.assertTrue(first["paused_by_gate"])
            self.assertEqual(first["paused_step"], 2)
            second = trainer.train(dict(BASE, dataset=data, out_dir=part_dir, steps=4, resume=True))
            self.assertNotIn("paused_by_gate", second)
            a, b = read_curve(os.path.join(root, "full")), read_curve(part_dir)
            self.assertEqual(sorted(a), [1, 2, 3, 4])
            self.assertEqual(sorted(b), [1, 2, 3, 4])
            for step in (1, 2, 3, 4):
                self.assertAlmostEqual(a[step], b[step], delta=1e-6, msg=f"step {step}")


if __name__ == "__main__":
    unittest.main()
