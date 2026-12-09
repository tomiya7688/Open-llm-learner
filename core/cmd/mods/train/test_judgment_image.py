# 画像の判断 Task（image→label・image-label）の学習・予測・評価と、結びつきの検査の試験（U226）。
# {"責務":{"module":"画像の判断 Task を image_label に接続し、矛盾の拒否・結びつきの改ざん拒否・往復を確かめる"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import judgment  # noqa: E402


def _img(v):
    return [[(v + r * 4 + c) % 256 for c in range(4)] for r in range(4)]


class JudgmentImageTest(unittest.TestCase):
    # {"責務":{"test_image_task_round_trip":"画像の判断の学習・予測・評価が往復し、task.json に image の結びつきが残ることを確かめる",
    #  "test_image_task_rejects_text_runtime":"画像の入力を文字の Runtime（linear-text）で扱うと拒否されることを確かめる",
    #  "test_tampered_image_binding_is_rejected":"task.json の入力種別を text に書き換えると、画像の予測が拒否されることを確かめる"}}

    def _dataset(self, tmp):
        rows = [{"pixels": _img(10), "label": "dark"}, {"pixels": _img(200), "label": "light"},
                {"pixels": _img(12), "label": "dark"}, {"pixels": _img(190), "label": "light"}]
        path = Path(tmp) / "rows.json"
        path.write_text(json.dumps(rows), encoding="utf-8")
        return str(path)

    def test_image_task_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = self._dataset(tmp)
            out = str(Path(tmp) / "img")
            res = judgment.judgment_image_train({"dataset": data, "out_dir": out, "steps": 50, "seed": 0})
            self.assertEqual(res["task"], {"input": "image", "output": "label", "runtime": "image-label"})
            bound = json.loads((Path(out) / judgment.TASK_FILE).read_text(encoding="utf-8"))
            self.assertEqual(bound["input"], "image")
            self.assertEqual(bound["runtime"], "image-label")
            pred = judgment.judgment_image_predict({"model_dir": out, "pixels": _img(11)})
            self.assertIn(pred["label"], {"dark", "light"})
            acc = judgment.judgment_image_evaluate({"model_dir": out, "dataset": data})
            self.assertEqual(acc["rows"], 4)
            self.assertGreaterEqual(acc["accuracy"], 0.0)

    def test_image_report_matches_accuracy(self):
        # 評価の表の正解率は、評価の正解率と一致する
        with tempfile.TemporaryDirectory() as tmp:
            data = self._dataset(tmp)
            out = str(Path(tmp) / "img")
            judgment.judgment_image_train({"dataset": data, "out_dir": out, "steps": 50, "seed": 0})
            report = judgment.judgment_image_report({"model_dir": out, "dataset": data})
            acc = judgment.judgment_image_evaluate({"model_dir": out, "dataset": data})
            self.assertAlmostEqual(report["accuracy"], acc["accuracy"])
            self.assertEqual(report["rows"], 4)

    def test_image_task_rejects_text_runtime(self):
        with self.assertRaises(ValueError):
            judgment.check_task({"input": "image", "output": "label"}, "linear-text")

    def test_tampered_image_binding_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = self._dataset(tmp)
            out = str(Path(tmp) / "img")
            judgment.judgment_image_train({"dataset": data, "out_dir": out, "steps": 20, "seed": 0})
            task_path = Path(out) / judgment.TASK_FILE
            doc = json.loads(task_path.read_text(encoding="utf-8"))
            doc["input"] = "text"
            task_path.write_text(json.dumps(doc), encoding="utf-8")
            with self.assertRaises(ValueError):
                judgment.judgment_image_predict({"model_dir": out, "pixels": _img(11)})


    def test_image_task_rejects_other_outputs_and_runtimes(self):
        # {"責務":{"test_image_task_rejects_other_outputs_and_runtimes":"出力が label 以外の画像 Task、別の Runtime の結びつき、task.json の無い成果物を拒否する（U253）"}}
        with self.assertRaises(ValueError):
            judgment.check_task({"input": "image", "output": "text"}, "image-label")
        with tempfile.TemporaryDirectory() as tmp:
            data = self._dataset(tmp)
            out = str(Path(tmp) / "img")
            judgment.judgment_image_train({"dataset": data, "out_dir": out, "steps": 20, "seed": 0})
            task_path = Path(out) / judgment.TASK_FILE
            doc = json.loads(task_path.read_text(encoding="utf-8"))
            doc["runtime"] = "linear-text"
            task_path.write_text(json.dumps(doc), encoding="utf-8")
            with self.assertRaises(ValueError):
                judgment.judgment_image_predict({"model_dir": out, "pixels": _img(11)})
            bare = str(Path(tmp) / "bare")
            Path(bare).mkdir()
            with self.assertRaises(ValueError):
                judgment.judgment_image_predict({"model_dir": bare, "pixels": _img(11)})


if __name__ == "__main__":
    unittest.main()
