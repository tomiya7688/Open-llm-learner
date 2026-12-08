#!/usr/bin/env python3
# 学習の記録（train_log.json）の項目と値を検査する試験（U65）。
# {"責務":{"TrainLogTest":"学習の記録に必要な項目があり、値が有限で、step が増えることを確かめる"},
#  "処理":["正しい記録と、項目や値を崩した記録を作り、検査の結果を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
import json
import math
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

REQUIRED = ("curve", "valid_loss", "torch", "device", "seconds", "train_bytes", "valid_bytes", "parameters")


def check_train_log(path):
    # {"責務":{"check_train_log":"train_log.json の項目と値を検査し、問題の一覧を返す（空なら問題なし）"},
    #  "処理":["必要な項目があるか見る","curve の step が増え、loss が有限か見る","valid_loss と bytes の値を見る"],
    #  "引数":{"path":"train_log.json のパス"},"戻り値":{"problems":"問題の文言の一覧（list）"}}
    problems = []
    with open(path, encoding="utf-8") as f:
        log = json.load(f)
    for key in REQUIRED:
        if key not in log:
            problems.append(f"項目がありません: {key}")
    curve = log.get("curve", [])
    last = -1
    for point in curve:
        if not isinstance(point.get("step"), int) or point["step"] <= last:
            problems.append(f"step が増えていません: {point.get('step')}")
            break
        last = point["step"]
        if not math.isfinite(float(point.get("loss", "nan"))):
            problems.append(f"損失が有限ではありません: step {point['step']}")
            break
    valid = log.get("valid_loss")
    if valid is not None and not math.isfinite(float(valid)):
        problems.append("valid_loss が有限ではありません")
    for key in ("train_bytes", "valid_bytes"):
        if isinstance(log.get(key), int) and log[key] <= 0:
            problems.append(f"{key} が 0 以下です")
    return problems


class TrainLogTest(unittest.TestCase):
    # {"責務":{"TrainLogTest":"学習の記録の検査が、正しい記録を通し、崩した記録を止めることを確かめる"}}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダを作る"},"処理":["記録を書くフォルダを用意する"]}
        self.dir = tempfile.mkdtemp(prefix="train-log-test-")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["作った記録を消す"]}
        for name in os.listdir(self.dir):
            os.remove(os.path.join(self.dir, name))
        os.rmdir(self.dir)

    def write(self, log):
        # {"責務":{"write":"記録を書き、パスを返す"},"引数":{"log":"記録（辞書）"},"戻り値":"パス（str）"}
        path = os.path.join(self.dir, "train_log.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(log, f)
        return path

    def good(self):
        # {"責務":{"good":"正しい記録の見本を返す"},"戻り値":{"log":"記録（辞書）"}}
        return {"curve": [{"step": 10, "loss": 2.0}, {"step": 20, "loss": 1.5}], "valid_loss": 1.6,
                "torch": "2.0", "device": "cpu", "seconds": 1.0, "train_bytes": 100, "valid_bytes": 10,
                "parameters": 1000}

    def test_good_log_has_no_problem(self):
        # {"責務":{"test_good_log_has_no_problem":"正しい記録に問題が出ないことを確かめる"}}
        self.assertEqual(check_train_log(self.write(self.good())), [])

    def test_missing_item_is_reported(self):
        # {"責務":{"test_missing_item_is_reported":"項目が抜けたら、その名前を問題として挙げることを確かめる"}}
        log = self.good()
        del log["device"]
        self.assertIn("項目がありません: device", check_train_log(self.write(log)))

    def test_step_must_increase(self):
        # {"責務":{"test_step_must_increase":"step が増えない記録を問題として挙げることを確かめる"}}
        log = self.good()
        log["curve"] = [{"step": 20, "loss": 1.0}, {"step": 10, "loss": 1.0}]
        self.assertTrue(any("step が増えていません" in p for p in check_train_log(self.write(log))))

    def test_nan_loss_is_reported(self):
        # {"責務":{"test_nan_loss_is_reported":"損失が有限でない記録を問題として挙げることを確かめる"}}
        log = self.good()
        log["curve"] = [{"step": 10, "loss": float("nan")}]
        self.assertTrue(any("損失が有限ではありません" in p for p in check_train_log(self.write(log))))

    def test_empty_bytes_is_reported(self):
        # {"責務":{"test_empty_bytes_is_reported":"学習データの大きさが 0 の記録を問題として挙げることを確かめる"}}
        log = self.good()
        log["train_bytes"] = 0
        self.assertIn("train_bytes が 0 以下です", check_train_log(self.write(log)))


if __name__ == "__main__":
    unittest.main()
