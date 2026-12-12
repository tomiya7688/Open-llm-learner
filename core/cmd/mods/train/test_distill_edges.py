#!/usr/bin/env python3
# 蒸留（distill）の境界の試験（U657）。教師の出力が空・語彙（ラベル）が合わない時に、学習の前に InputError で拒否することを確かめる。
# {"責務":{"module":"空のデータ・短すぎるデータ・教師の成果物の欠け・語彙の不一致を、InputError で拒否することを確かめる"},
#  "処理":["小さな教師を一度だけ学習する（クラスで共有する）","空のデータ・文脈より短いデータ・データの無い時を拒否するか確かめる","教師の成果物が欠けた時・語彙の大きさが合わない時を拒否するか確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"},
#  "補足":"拒否はすべて学習の前に起きるため、試験は速い。既存の試験（test_distill）は書き換えない。"}
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import distill  # noqa: E402
import trainer  # noqa: E402

TEACHER = {"arch": "transformer", "d_model": 32, "n_layer": 2, "n_head": 2, "context": 16,
           "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "steps": 40}


class DistillEdgeTest(unittest.TestCase):
    # {"責務":{"DistillEdgeTest":"蒸留の境界（空のデータ・語彙の不一致・教師の欠け）の拒否を確かめる"}}

    @classmethod
    def setUpClass(cls):
        # {"責務":{"setUpClass":"一時フォルダに教師の成果物とデータを一度だけ作る"},"処理":["データを書く","教師を学習する"],"引数":[],"戻り値":[]}
        cls._tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls._tmp.name)
        cls.data = cls.root / "d.txt"
        cls.data.write_text("the cat sat on the mat. " * 60, encoding="utf-8")
        cls.teacher = cls.root / "teacher"
        trainer.train({**TEACHER, "dataset": str(cls.data), "out_dir": str(cls.teacher)})

    @classmethod
    def tearDownClass(cls):
        # {"責務":{"tearDownClass":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        cls._tmp.cleanup()

    def _req(self, **over):
        # {"責務":{"_req":"蒸留の基本の入力を作る（上書き項目を反映する）"},"引数":{"over":"上書きする項目"},"戻り値":{"req":"入力"}}
        base = {"teacher_dir": str(self.teacher), "out_dir": str(Path(tempfile.mkdtemp()) / "student"),
                "dataset": str(self.data), "arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2,
                "context": 16, "steps": 5, "lr": 0.01, "seed": 0, "device": "cpu"}
        base.update(over)
        return base

    def _write_data(self, text):
        # {"責務":{"_write_data":"学習データを一時フォルダに書き、そのパスを返す"},"引数":{"text":"データの中身"},"戻り値":{"path":"データのパス"}}
        path = Path(tempfile.mkdtemp()) / "data.txt"
        path.write_text(text, encoding="utf-8")
        return str(path)

    def test_empty_dataset_is_refused(self):
        # 空のファイルは「学習データが空です」の InputError になり、学習に進まない
        with self.assertRaises(trainer.InputError) as cm:
            distill.distill(self._req(dataset=self._write_data("")))
        self.assertIn("空", str(cm.exception))

    def test_dataset_shorter_than_context_is_refused(self):
        # 文脈長＋1 より短いデータは InputError（教師の出力を作れない長さ）
        with self.assertRaises(trainer.InputError):
            distill.distill(self._req(dataset=self._write_data("ab"), context=16))

    def test_missing_dataset_is_refused(self):
        # データのファイルが無いと InputError
        with self.assertRaises(trainer.InputError):
            distill.distill(self._req(dataset=str(Path(tempfile.mkdtemp()) / "none.txt")))

    def test_teacher_without_weights_is_refused(self):
        # 教師の成果物（model.pt）が欠けると、教師の出力を作れないので InputError
        bare = Path(tempfile.mkdtemp()) / "teacher"
        bare.mkdir()
        shutil.copy2(self.teacher / "config.json", bare / "config.json")
        with self.assertRaises(trainer.InputError):
            distill.distill(self._req(teacher_dir=str(bare)))

    def test_teacher_vocab_mismatch_is_refused(self):
        # 教師の config.json の語彙の大きさが、統合の数と合わないと InputError（語彙（ラベル）の不一致）
        bad = Path(tempfile.mkdtemp()) / "teacher"
        shutil.copytree(self.teacher, bad)
        cfg_path = bad / "config.json"
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        cfg["vocab_size"] = cfg["vocab_size"] + 1
        cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
        with self.assertRaises(trainer.InputError):
            distill.distill(self._req(teacher_dir=str(bad)))


if __name__ == "__main__":
    unittest.main()
