# 学習の進みの保存（U1322）の試験。progress が一行ずつの JSON で追記されること、読み出しが壊れた行を飛ばすこと、
# 直近の秒数が待ち時間の推定（wait_estimate）で求まること、記録が無い時は None のままであることを確かめる。
# {"責務":{"module":"progress.jsonl の追記・読み出しと、速度の取得（seconds_per_iter_from_progress）までの一連を確かめる"},
#  "処理":["追記した行が一行ずつの JSON になるかを確かめる","壊れた行や形の違う行を読み出しが飛ばすかを確かめる","直近の秒数と推定の値を確かめる","記録が無い時の None を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダに書く（終わると消える）"}}
import json
import os
import tempfile
import unittest

import trainer
import wait_estimate


# {"責務":{"ProgressLogTest":"progress.jsonl の追記・読み出し・速度の取得・記録が無い時の None を確かめる"},"引数":{},"戻り値":{},"副作用":"なし"}
class ProgressLogTest(unittest.TestCase):
    # 試験ごとに一時フォルダを作り、終わったら消す
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.out_dir = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    # {"責務":{"test_append_writes_one_json_line_per_progress":"追記は progress 1 回につき改行で区切られた 1 行の JSON になる"}}
    def test_append_writes_one_json_line_per_progress(self):
        trainer.append_progress_log(self.out_dir, {"step": 10, "elapsed_seconds": 5.0, "loss": 1.5})
        trainer.append_progress_log(self.out_dir, {"step": 20, "elapsed_seconds": 11.0, "note": "改行\nを含む"})
        path = os.path.join(self.out_dir, trainer.PROGRESS_LOG_NAME)
        with open(path, "r", encoding="utf-8") as f:
            lines = f.read().split("\n")
        self.assertEqual(lines[-1], "")  # 末尾は改行で終わる
        lines = lines[:-1]
        self.assertEqual(len(lines), 2)
        for line in lines:
            rec = json.loads(line)  # 一行ずつ JSON として読める
            self.assertEqual(rec["name"], "progress")
        self.assertEqual(json.loads(lines[1])["data"]["note"], "改行\nを含む")

    # {"責務":{"test_read_skips_broken_lines":"壊れた行・辞書でない行・progress でない行は飛ばし、残りを古い順に返す"}}
    def test_read_skips_broken_lines(self):
        path = os.path.join(self.out_dir, trainer.PROGRESS_LOG_NAME)
        good1 = json.dumps({"name": "progress", "data": {"step": 1, "elapsed_seconds": 1.0}})
        good2 = json.dumps({"name": "progress", "data": {"step": 2, "elapsed_seconds": 2.0}})
        other = json.dumps({"name": "model", "data": {"arch": "transformer"}})
        lines = [good1, '{"name": "progress", "data": {"step": 3', "", "[1, 2]", other, "null",
                 json.dumps({"name": "progress", "data": "数ではない"}), good2]
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        got = trainer.read_progress_log(self.out_dir)
        self.assertEqual(got, [{"step": 1, "elapsed_seconds": 1.0}, {"step": 2, "elapsed_seconds": 2.0}])

    # {"責務":{"test_speed_from_appended_log":"追記された記録から、直近の 1 反復の秒数と待ち時間の推定が求まる"}}
    def test_speed_from_appended_log(self):
        trainer.append_progress_log(self.out_dir, {"step": 10, "elapsed_seconds": 5.0})
        trainer.append_progress_log(self.out_dir, {"step": 20, "elapsed_seconds": 11.0})
        progress = trainer.read_progress_log(self.out_dir)
        speed = wait_estimate.seconds_per_iter_from_progress(progress)
        self.assertAlmostEqual(speed, 0.6)
        self.assertAlmostEqual(wait_estimate.estimate_wait_seconds(speed, 3), 1.8)

    # {"責務":{"test_none_when_no_record":"記録が無い（ファイルが無い・点が 1 つだけ・壊れた行しか無い）時は速度が None、推定も None"}}
    def test_none_when_no_record(self):
        progress = trainer.read_progress_log(self.out_dir)  # ファイルが無い
        self.assertEqual(progress, [])
        self.assertIsNone(wait_estimate.seconds_per_iter_from_progress(progress))
        self.assertIsNone(wait_estimate.estimate_wait_seconds(
            wait_estimate.seconds_per_iter_from_progress(progress), 2))

        trainer.append_progress_log(self.out_dir, {"step": 1, "elapsed_seconds": 1.0})  # 点が 1 つだけ
        self.assertIsNone(wait_estimate.seconds_per_iter_from_progress(trainer.read_progress_log(self.out_dir)))

        path = os.path.join(self.out_dir, trainer.PROGRESS_LOG_NAME)
        with open(path, "w", encoding="utf-8") as f:
            f.write("壊れた行\n{\n")  # 読める行が無い
        self.assertEqual(trainer.read_progress_log(self.out_dir), [])
        self.assertIsNone(wait_estimate.seconds_per_iter_from_progress(trainer.read_progress_log(self.out_dir)))


if __name__ == "__main__":
    unittest.main()
