# 学習前の manifest 検証（U558）の試験。
import json
import os
import tempfile
import unittest

import dataset_manifest as dm
import trainer


class DatasetManifestGateTest(unittest.TestCase):
    # 入力ファイルと一致する manifest を一時フォルダに作る
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.data = os.path.join(self.tmp.name, "a.txt")
        with open(self.data, "w", encoding="utf-8") as f:
            f.write("alpha\n")
        self.mpath = os.path.join(self.tmp.name, "m.json")
        dm.write_manifest(self.mpath, dm.build_manifest([self.data], {}, 1))

    def test_match_passes(self):
        trainer.check_dataset_manifest({"dataset": self.data, "dataset_manifest": self.mpath})

    def test_mismatch_rejected_in_japanese(self):
        with open(self.data, "w", encoding="utf-8") as f:
            f.write("changed\n")
        with self.assertRaises(trainer.InputError) as cm:
            trainer.check_dataset_manifest({"dataset": self.data, "dataset_manifest": self.mpath})
        self.assertIn("一致しない", str(cm.exception))

    def test_train_stops_before_learning_on_mismatch(self):
        with open(self.data, "w", encoding="utf-8") as f:
            f.write("changed\n")
        out = os.path.join(self.tmp.name, "out")
        with self.assertRaises(trainer.InputError):
            trainer.train({"dataset": self.data, "out_dir": out, "dataset_manifest": self.mpath})
        self.assertFalse(os.path.exists(out))

    def test_pipeline_run_stops_on_mismatch(self):
        with open(self.data, "w", encoding="utf-8") as f:
            f.write("changed\n")
        spec = {"steps": [{"op": "train", "args": {"dataset": self.data, "out_dir": os.path.join(self.tmp.name, "o"), "dataset_manifest": self.mpath}}]}
        r = trainer.pipeline_run_op({"spec": spec})
        self.assertFalse(r["ok"])
        self.assertIn("一致しない", r["steps"][0]["error"])

    def test_missing_manifest_file_rejected(self):
        with self.assertRaises(trainer.InputError) as cm:
            trainer.check_dataset_manifest({"dataset": self.data, "dataset_manifest": os.path.join(self.tmp.name, "none.json")})
        self.assertIn("見つかりません", str(cm.exception))

    def test_not_specified_is_noop(self):
        self.assertIsNone(trainer.check_dataset_manifest({"dataset": self.data}))

    def test_broken_manifest_rejected(self):
        with open(self.mpath, "w", encoding="utf-8") as f:
            f.write("{")
        with self.assertRaises(trainer.InputError):
            trainer.check_dataset_manifest({"dataset": self.data, "dataset_manifest": self.mpath})


if __name__ == "__main__":
    unittest.main()
