#!/usr/bin/env python3
# 画面の「停止」から「チェックポイントから再開」までの流れを通す試験（W3）。停止の要求で途中の状態が保存され、同じ設定の再開で続きから学習し、通しの学習と損失が一致することを確かめる。
# {"責務":{"test_stop_resume_screen_flow.py":"停止要求（request_stop）→ 途中保存 → resume で続きから学習、の流れを学習の入口（trainer.train）で通す"},
#  "処理":["同じ設定で 4 反復を通しで学習し、基準の損失を取る","進みの出力（emit）の progress が 2 反復に届いた時に request_stop で停止を要求する","停止の結果（stopped・stopped_at_step）と、途中の状態が残ったことを確かめる","同じ設定で resume=True にして 4 反復まで続け、再開の出力（resume）が出て、各反復の損失が基準と 1e-6 以内で一致することを確かめる"],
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


# {"責務":{"stop_after_step":"学習の進みの出力のうち、指定の反復に届いた時に、その out_dir へ停止を要求する"},
#  "処理":["emit を差し替えて、progress の step が指定の値になった時に request_stop を呼ぶ","元の出力（標準出力の EVENT 行）は同じように流す"],
#  "引数":{"out_dir":"停止を要求する学習の out_dir","step":"停止を要求する反復の番号"},
#  "戻り値":{"restore":"元の emit に戻す関数"},
#  "副作用":{"メモリ":"trainer.emit を差し替える（restore で戻す）"}}
def stop_after_step(out_dir, step):
    # {"責務":{"stop_after_step":"進みの出力を見て、指定の反復で停止を要求する"},"引数":{"out_dir":"学習の out_dir","step":"反復の番号"},"戻り値":{"restore":"元の emit に戻す関数"},"副作用":{"メモリ":"trainer.emit を差し替える"}}
    original = trainer.emit

    def hooked(name, data):
        # {"責務":{"hooked":"元の出力を流し、progress が指定の反復に届いたら停止を要求する"},"引数":{"name":"出力の名前","data":"出力の内容"},"戻り値":{"なし":"返さない"},"副作用":{"メモリ":"停止の印を立てる"}}
        original(name, data)
        if name == "progress" and data.get("step") == step:
            trainer.request_stop(out_dir)  # 画面の「停止」と同じ入口

    trainer.emit = hooked
    return lambda: setattr(trainer, "emit", original)


# {"責務":{"read_curve":"学習の結果の保存先の進みの記録から、反復ごとの損失を読む"},
#  "引数":{"out":"成果物のフォルダ"},"戻り値":{"losses":"反復数から損失への辞書"},
#  "副作用":{},"エラー":{}}
def read_curve(out):
    return {e["step"]: e["loss"] for e in trainer.read_progress_log(out)}


class StopResumeScreenFlowTest(unittest.TestCase):
    # {"責務":{"StopResumeScreenFlowTest":"停止から再開までの流れの試験"},"処理":["1 件の試験で、停止→再開→通しとの比較を行う"],"引数":[],"戻り値":[],"副作用":{}}

    def test_stop_then_resume_with_same_settings_matches_straight_run(self):
        with tempfile.TemporaryDirectory() as root:
            data = os.path.join(root, "data.txt")
            Path(data).write_text("the cat sat on the mat. " * 40, encoding="utf-8")
            full = trainer.train(dict(BASE, dataset=data, out_dir=os.path.join(root, "full"), steps=4))
            self.assertNotIn("stopped", full)

            part_dir = os.path.join(root, "part")
            # 既定の checkpoint_every（0）のままでも、停止の時は途中の状態が残ることを確かめる
            restore = stop_after_step(os.path.abspath(part_dir), 2)
            try:
                first = trainer.train(dict(BASE, dataset=data, out_dir=part_dir, steps=4))
            finally:
                restore()
            self.assertTrue(first.get("stopped"))
            self.assertEqual(first["stopped_at_step"], 2)
            self.assertTrue(os.path.exists(os.path.join(part_dir, "checkpoint.pt")))

            # 同じ設定で「チェックポイントから再開」を入れて続きから学習する
            second = trainer.train(dict(BASE, dataset=data, out_dir=part_dir, steps=4, resume=True))
            self.assertNotIn("stopped", second)
            a, b = read_curve(os.path.join(root, "full")), read_curve(part_dir)
            self.assertEqual(sorted(a), [1, 2, 3, 4])
            self.assertEqual(sorted(b), [1, 2, 3, 4])
            for step in (1, 2, 3, 4):
                self.assertAlmostEqual(a[step], b[step], delta=1e-6, msg=f"step {step}")


if __name__ == "__main__":
    unittest.main()
