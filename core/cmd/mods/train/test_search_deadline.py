#!/usr/bin/env python3
# 学習率の探索の時間枠（U662）の試験。時間枠の終わりで、途中までの結果を返して止めることを確かめる。
# {"責務":{"SearchDeadlineTest":"tune.lr_search の deadline_seconds が、次の試行へ進まず途中の結果で止めることを確かめる"},
#  "処理":["偽の時計と偽の学習で、試行の数を数える","時間枠が無ければ全部、有ればここまでの結果で止まることを見る","不正な値を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auto_tune  # noqa: E402
import trainer  # noqa: E402
import tune  # noqa: E402


# {"責務":{"FakeClock":"呼ぶたびに一定の秒数だけ進む偽の時計"},"引数":{"step":"1 回で進む秒数"},"戻り値":"現在の秒数"}
class FakeClock:
    def __init__(self, step):
        self.t = 0.0
        self.step = step

    def __call__(self):
        self.t += self.step
        return self.t


# {"責務":{"fake_train":"学習の代わりに結果の形だけを作り、成果物のフォルダを作る"},"引数":{"req":"train の入力"},"戻り値":"valid_loss と valid_perplexity"}
def fake_train(req):
    Path(req["out_dir"]).mkdir(parents=True, exist_ok=True)
    return {"valid_loss": req["lr"], "valid_perplexity": 2.0}


class SearchDeadlineTest(unittest.TestCase):
    # {"責務":{"SearchDeadlineTest":"lr_search の時間枠の試験"},"引数":[],"戻り値":[]}

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.out = str(Path(self._tmp.name) / "o")

    def tearDown(self):
        self._tmp.cleanup()

    def _run(self, step, **extra):
        # {"責務":{"_run":"偽の時計・偽の学習で 4 候補の探索を走らせ、(結果, 学習の回数) を返す"},"引数":{"step":"時計が 1 回で進む秒数"},"戻り値":"(結果, 回数)"}
        with mock.patch.object(tune, "_now", FakeClock(step)), \
             mock.patch.object(trainer, "train", side_effect=fake_train) as m:
            res = tune.lr_search({"dataset": "d", "out_dir": self.out, "lrs": [0.01, 0.003, 0.001, 0.0003],
                                  "steps": 8, **extra})
        return res, m.call_count

    def test_no_deadline_runs_every_candidate(self):
        res, n = self._run(100)
        self.assertEqual(n, 4)
        self.assertFalse(res["stopped_by_deadline"])

    def test_deadline_stops_with_partial_results(self):
        # 時計は 1 回の呼び出しで 10 秒進む。開始で 10、最初の試行の後で 20（経過 10 < 25）、次で 30（経過 20 < 25）、その次で 40（経過 30 >= 25）
        res, n = self._run(10, deadline_seconds=25)
        self.assertEqual(n, 3)
        self.assertTrue(res["stopped_by_deadline"])
        self.assertEqual(len(res["table"]), 3)
        self.assertEqual(res["best_lr"], 0.001)  # 終えた 3 つの中で損失が最小
        self.assertTrue((Path(self.out) / "best").is_dir())

    def test_first_trial_always_finishes(self):
        res, n = self._run(1000, deadline_seconds=1)
        self.assertEqual(n, 1)
        self.assertTrue(res["stopped_by_deadline"])
        self.assertEqual(res["best_lr"], 0.01)

    def test_deadline_is_not_passed_to_train(self):
        with mock.patch.object(tune, "_now", FakeClock(1)), \
             mock.patch.object(trainer, "train", side_effect=fake_train) as m:
            tune.lr_search({"dataset": "d", "out_dir": self.out, "lrs": [0.01], "steps": 4, "deadline_seconds": 50})
        self.assertNotIn("deadline_seconds", m.call_args[0][0])

    def test_bad_deadline_is_refused(self):
        for bad in (0, -1, True, "5"):
            with self.subTest(bad=bad), self.assertRaises(trainer.InputError):
                tune.lr_search({"dataset": "d", "out_dir": self.out, "lrs": [0.01], "deadline_seconds": bad})

    def test_auto_tune_passes_its_budget_as_the_deadline(self):
        fake = {"table": [], "best_lr": 0.003, "best_dir": "x", "stopped_by_deadline": True}
        with mock.patch.object(tune, "lr_search", return_value=fake) as m, \
             mock.patch("timing.measure_step_seconds", return_value=0.01):
            res = auto_tune.auto_tune_op({"dataset": "d", "out_dir": "o", "arch": "transformer", "budget_seconds": 60})
        self.assertEqual(m.call_args[0][0]["deadline_seconds"], 60)
        self.assertTrue(res["stopped_by_deadline"])


if __name__ == "__main__":
    unittest.main()
