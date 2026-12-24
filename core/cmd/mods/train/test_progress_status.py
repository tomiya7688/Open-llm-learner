# progress_status（進みの保存庫）と progress_status_op（読む操作）の試験。
# 確かめること: (a) start・update・read の往復、(b) 無い仕事は None、(c) 操作の found が真偽で分かれる、(d) 不正な params は TypeError・ValueError、(e) 評価の進みが job_id 付きの時だけ保存される
import json
import os
import tempfile
import unittest

import assist_ops_progress
import progress_status
import ranker


class TestProgressStatusStore(unittest.TestCase):
    # {"責務":"保存庫の往復（start・update・read）を確かめる","処理":["一時フォルダを作る","start で 0/5 を書き、read で 0/5 の割合 0.0 を得る","update で 3 にし、read で 3/5 を得る","保存ファイルが JSON として読めることを確かめる"],"引数":{},"戻り値":{"型":"None"},"副作用":{"ファイル":"一時フォルダの中だけ"},"エラー":{}}
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.base = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def test_start_update_read_round_trip(self):
        progress_status.start("job1", 5, base_dir=self.base)
        snap = progress_status.read("job1", base_dir=self.base)
        self.assertEqual(snap, {"done": 0, "total": 5, "fraction": 0.0})
        progress_status.update("job1", 3, base_dir=self.base)
        snap = progress_status.read("job1", base_dir=self.base)
        self.assertEqual(snap["done"], 3)
        self.assertEqual(snap["total"], 5)
        self.assertAlmostEqual(snap["fraction"], 0.6)
        # 保存ファイルは JSON として読め、一時ファイルは残らない
        with open(os.path.join(self.base, "job1.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f), {"done": 3, "total": 5})
        self.assertEqual([n for n in os.listdir(self.base) if n.endswith(".tmp")], [])

    def test_missing_job_returns_none(self):
        self.assertIsNone(progress_status.read("nope", base_dir=self.base))

    def test_update_without_start_raises(self):
        with self.assertRaises(ValueError):
            progress_status.update("never", 1, base_dir=self.base)

    def test_bad_job_id_raises(self):
        with self.assertRaises(ValueError):
            progress_status.start("../escape", 3, base_dir=self.base)
        with self.assertRaises(TypeError):
            progress_status.read(7, base_dir=self.base)


class TestProgressStatusOp(unittest.TestCase):
    # {"責務":"progress_status_op の規格（名前・found・型の誤り）を確かめる","処理":["名前が固定の文字列で OPS に入っているか確かめる","記録の無い job_id で found が偽になることを確かめる","記録のある job_id で done と total が返ることを確かめる","不正な params で TypeError・ValueError になることを確かめる"],"引数":{},"戻り値":{"型":"None"},"副作用":{"ファイル":"既定の保存先（一時フォルダへ切り替えて使う）"},"エラー":{}}
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._old_dir = progress_status.DEFAULT_DIR
        progress_status.DEFAULT_DIR = self._tmp.name

    def tearDown(self):
        progress_status.DEFAULT_DIR = self._old_dir
        self._tmp.cleanup()

    def test_name_is_registered(self):
        self.assertEqual(assist_ops_progress.OP_NAME, "progress_status_op")
        self.assertIn("progress_status_op", assist_ops_progress.OPS)

    def test_op_found_and_not_found(self):
        self.assertEqual(assist_ops_progress.run_progress_status({"job_id": "absent"}), {"found": False})
        progress_status.start("present", 4)
        progress_status.update("present", 2)
        out = assist_ops_progress.run_progress_status({"job_id": "present"})
        self.assertEqual((out["done"], out["total"]), (2, 4))

    def test_bad_params_raise(self):
        with self.assertRaises(TypeError):
            assist_ops_progress.run_progress_status(["job1"])
        with self.assertRaises(ValueError):
            assist_ops_progress.run_progress_status({"job_id": ""})
        with self.assertRaises(ValueError):
            assist_ops_progress.run_progress_status({})


class TestRankerProgressFlag(unittest.TestCase):
    # {"責務":"ranker_evaluate が job_id 付きの時だけ進みを保存することを確かめる（一問ごとの保存は progress_status を通る）","処理":["progress を渡す呼び出しを捕まえ、job_id なしでは保存先が増えないことを確かめる","進みの記録の関数を差し替えて、job_id ありの時に start と update が呼ばれることを確かめる"],"引数":{},"戻り値":{"型":"None"},"副作用":{"ファイル":"なし（記録の関数を差し替える）"},"エラー":{}}
    def test_progress_called_only_with_job_id(self):
        calls = []
        old_start, old_update = progress_status.start, progress_status.update
        progress_status.start = lambda job, total, base_dir=None: calls.append(("start", job, total))
        progress_status.update = lambda job, done, base_dir=None: calls.append(("update", job, done))
        try:
            # 学習用の組（問い・候補・正解）を一時ファイルに書いて評価する
            with tempfile.TemporaryDirectory() as d:
                ds = os.path.join(d, "ds.tsv")
                with open(ds, "w", encoding="utf-8") as f:
                    f.write("q1\tc1\t1\nq1\tc2\t0\n")
                model = os.path.join(d, "m")
                ranker.ranker_train({"dataset": ds, "out_dir": model, "epochs": 1})
                ranker.ranker_evaluate({"model_dir": model, "dataset": ds})
                self.assertEqual(calls, [])
                ranker.ranker_evaluate({"model_dir": model, "dataset": ds, "job_id": "ev1"})
                self.assertEqual(calls, [("start", "ev1", 1), ("update", "ev1", 1)])
        finally:
            progress_status.start, progress_status.update = old_start, old_update


if __name__ == "__main__":
    unittest.main()
