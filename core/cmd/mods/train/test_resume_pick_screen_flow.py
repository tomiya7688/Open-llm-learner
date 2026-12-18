#!/usr/bin/env python3
# 学習画面の「一覧から途中経過を選んで再開」の流れを通す試験（W15）。停止で残った途中経過を成果物の置き場の一覧（artifact_list）で見つけ、
# 一覧に出た保存先を、チェックポイントから再開の指定で学習の入口（trainer.train）へ渡し、続きから学習することを確かめる。
# {"責務":{"test_resume_pick_screen_flow.py":"一覧の取得（learn_files.list_artifacts）→ 途中経過の行を選ぶ → resume=True で続きから学習、の流れを通す"},
#  "処理":["同じ設定で 4 反復を通しで学習し、基準の損失を取る","別の保存先で 2 反復の時に停止を要求し、途中経過を残す",
#    "置き場の一覧を取り、途中経過（has_checkpoint）の行が選べることを確かめる","選んだ行の保存先で resume=True にし、再開の出力（resume）の from_step が 2 であることを確かめる",
#    "続きの損失が基準と 1e-6 以内で一致し、停止の印が残らないことを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"tempfile の一時フォルダだけに書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402
import learn_files  # noqa: E402
import test_stop_resume_screen_flow as base  # noqa: E402  （試験の部品だけを使う。試験クラスは読み込まない）


# {"責務":{"capture_resume_events":"学習の出力のうち resume の出力を集めて返す"},
#  "処理":["emit を差し替え、名前が resume の出力の data を一覧に入れる","元の出力は同じように流す"],
#  "引数":{"sink":"集める一覧"},"戻り値":{"restore":"元の emit に戻す関数"},
#  "副作用":{"メモリ":"trainer.emit を差し替える（restore で戻す）"}}
def capture_resume_events(sink):
    # {"責務":{"capture_resume_events":"resume の出力を sink に入れる"},"引数":{"sink":"集める一覧"},"戻り値":{"restore":"元の emit に戻す関数"},"副作用":{"メモリ":"trainer.emit を差し替える"}}
    original = trainer.emit

    def hooked(name, data):
        # {"責務":{"hooked":"元の出力を流し、resume の出力を sink に残す"},"引数":{"name":"出力の名前","data":"出力の内容"},"戻り値":{"なし":"返さない"},"副作用":{"メモリ":"sink に追加する"}}
        original(name, data)
        if name == "resume":
            sink.append(data)

    trainer.emit = hooked
    return lambda: setattr(trainer, "emit", original)


class ResumePickScreenFlowTest(unittest.TestCase):
    # {"責務":{"ResumePickScreenFlowTest":"一覧から途中経過を選んで再開する流れの試験"},"処理":["1 件の試験で、一覧の取得→選択→再開→通しとの比較を行う"],"引数":[],"戻り値":[],"副作用":{}}

    def test_pick_checkpoint_from_list_and_resume_matches_straight_run(self):
        with tempfile.TemporaryDirectory() as root:
            data = os.path.join(root, "data.txt")
            Path(data).write_text("the cat sat on the mat. " * 40, encoding="utf-8")
            models = os.path.join(root, "models")
            os.mkdir(models)

            # 通しの学習（基準）
            full = trainer.train(dict(base.BASE, dataset=data, out_dir=os.path.join(models, "full"), steps=4))
            self.assertNotIn("stopped", full)

            # 途中で停止し、途中経過を置き場の中に残す
            part_dir = os.path.abspath(os.path.join(models, "part"))
            restore = base.stop_after_step(part_dir, 2)
            try:
                first = trainer.train(dict(base.BASE, dataset=data, out_dir=part_dir, steps=4))
            finally:
                restore()
            self.assertTrue(first.get("stopped"))

            # 一覧（artifact_list と同じ取得）から途中経過の行を選ぶ
            listed = learn_files.list_artifacts({"root": models})
            rows = {e["name"]: e for e in listed["entries"]}
            self.assertTrue(rows["part"]["has_checkpoint"])
            self.assertFalse(rows["full"]["has_checkpoint"])
            picked = os.path.join(listed["root"], "part")

            # 選んだ保存先で「チェックポイントから再開」を入れて続きから学習する
            resumes = []
            restore = capture_resume_events(resumes)
            try:
                second = trainer.train(dict(base.BASE, dataset=data, out_dir=picked, steps=4, resume=True))
            finally:
                restore()
            self.assertNotIn("stopped", second)
            self.assertEqual(len(resumes), 1)
            self.assertEqual(resumes[0]["from_step"], 2)

            a = base.read_curve(os.path.join(models, "full"))
            b = base.read_curve(picked)
            self.assertEqual(sorted(a), [1, 2, 3, 4])
            self.assertEqual(sorted(b), [1, 2, 3, 4])
            for step in (1, 2, 3, 4):
                self.assertAlmostEqual(a[step], b[step], delta=1e-6, msg=f"step {step}")


if __name__ == "__main__":
    unittest.main()
