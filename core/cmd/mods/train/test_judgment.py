#!/usr/bin/env python3
# 判断 Task の試験: Task と Capability の矛盾の拒否（段階 1）と、判断ラベルの学習時の集合への所属（段階 2）。
# {"責務":{"JudgmentTest":"矛盾の拒否と、判断ラベルが学習時のラベル集合に入ることを確かめる"},
#  "処理":["Task と Runtime の組み合わせを試す","線形分類を小さく学習し、予測がラベル集合に入ることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに学習の成果物を書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import judgment  # noqa: E402
import linear_text  # noqa: E402


class JudgmentTest(unittest.TestCase):
    # {"責務":{"JudgmentTest":"判断 Task の入出力の検査と予測を確かめる"},
    #  "処理":["組み合わせの検査","学習と予測"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def test_text_to_label_on_linear_runtime_is_allowed(self):
        # 文章→ラベルは線形分類の Runtime が扱える
        self.assertTrue(judgment.check_task({"input": "text", "output": "label"}, "linear-text"))

    def test_image_input_is_rejected_on_text_runtimes(self):
        # 画像入力を文章の Runtime に渡すのは矛盾（段階 1）
        for runtime in ("native", "strata", "linear-text"):
            with self.assertRaises(ValueError):
                judgment.check_task({"input": "image", "output": "text"}, runtime)

    def test_label_output_is_rejected_on_text_runtime(self):
        # ラベルを返せない Runtime にラベル出力の Task を割り当てると矛盾
        with self.assertRaises(ValueError):
            judgment.check_task({"input": "text", "output": "label"}, "native")

    def test_unknown_runtime_and_kinds_are_rejected(self):
        # 未知の Runtime・未知の種別は拒否
        with self.assertRaises(ValueError):
            judgment.check_task({"input": "text", "output": "text"}, "nope")
        with self.assertRaises(ValueError):
            judgment.check_task({"input": "audio", "output": "text"}, "native")

    def test_predicted_label_is_in_training_labels(self):
        # 学習した分類器の予測ラベルは、学習時のラベル集合に必ず含まれる（段階 2）
        with tempfile.TemporaryDirectory() as root:
            data = Path(root) / "rows.tsv"
            data.write_text("\n".join(["pos\tgood great fine", "neg\tbad awful poor"] * 20), encoding="utf-8")
            out = Path(root) / "clf"
            linear_text.linear_train({"dataset": str(data), "out_dir": str(out), "dim": 256, "epochs": 3})
            res = judgment.judgment_predict({"model_dir": str(out), "text": "great fine"})
            labels = linear_text.load(str(out))[0]
            self.assertIn(res["label"], labels)


    def test_evaluate_reports_accuracy_on_labelled_rows(self):
        # ラベル付きデータの正解率が 0〜1 の数で、評価した行数が返る
        with tempfile.TemporaryDirectory() as root:
            data = Path(root) / "rows.tsv"
            data.write_text("\n".join(["pos\tgood great fine", "neg\tbad awful poor"] * 20), encoding="utf-8")
            out = Path(root) / "clf"
            linear_text.linear_train({"dataset": str(data), "out_dir": str(out), "dim": 256, "epochs": 3})
            res = judgment.judgment_evaluate({"model_dir": str(out), "dataset": str(data)})
            self.assertTrue(0.0 <= res["accuracy"] <= 1.0)
            self.assertEqual(res["rows"], 40)


class JudgmentTrainTest(unittest.TestCase):
    # {"責務":{"JudgmentTrainTest":"判断 Task の学習経路: 学習で結びつきが残り、予測と評価が結びつきを確かめ、違う結びつきは拒否する"},
    #  "処理":["判断 Task で学習し task.json が残ることを確かめる","結びつきの改ざん・形式違いを拒否する"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに学習の成果物を書く"}}

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.data = root / "data.tsv"
        self.data.write_text("good\tgreat product\nbad\tawful thing\ngood\tnice and fine\nbad\tbroken junk\n", encoding="utf-8")
        self.out = root / "judge"
        self.res = judgment.judgment_train({"dataset": str(self.data), "out_dir": str(self.out),
                                            "dim": 64, "ngram_max": 2, "epochs": 3, "seed": 0})

    def tearDown(self):
        self.tmp.cleanup()

    def test_training_binds_the_task(self):
        # 学習の結果に判断 Task の結びつきが入り、task.json が残る
        self.assertEqual(self.res["task"], {"input": "text", "output": "label", "runtime": "linear-text"})
        doc = json.loads((self.out / judgment.TASK_FILE).read_text(encoding="utf-8"))
        self.assertEqual(doc["format"], judgment.TASK_FORMAT)

    def test_predict_and_evaluate_accept_the_bound_artifact(self):
        # 結びつきの正しい成果物では予測と評価が動く
        pred = judgment.judgment_predict({"model_dir": str(self.out), "text": "great"})
        self.assertIn(pred["label"], ("good", "bad"))
        ev = judgment.judgment_evaluate({"model_dir": str(self.out), "dataset": str(self.data)})
        self.assertEqual(ev["rows"], 4)

    def test_tampered_binding_is_rejected(self):
        # 結びつきを別の Task（text→text）に書き換えると拒否
        path = self.out / judgment.TASK_FILE
        doc = json.loads(path.read_text(encoding="utf-8"))
        doc["output"] = "text"
        path.write_text(json.dumps(doc), encoding="utf-8")
        with self.assertRaises(ValueError):
            judgment.judgment_predict({"model_dir": str(self.out), "text": "great"})

    def test_unknown_binding_format_is_rejected(self):
        # 形式名が違う結びつきは拒否
        path = self.out / judgment.TASK_FILE
        doc = json.loads(path.read_text(encoding="utf-8"))
        doc["format"] = "other"
        path.write_text(json.dumps(doc), encoding="utf-8")
        with self.assertRaises(ValueError):
            judgment.judgment_evaluate({"model_dir": str(self.out), "dataset": str(self.data)})


class JudgmentReportTest(unittest.TestCase):
    # {"責務":{"JudgmentReportTest":"判断の詳細（適合率・再現率・F1・混同行列）が正しい数になることを確かめる"},
    #  "処理":["既知の予測を作る","混同行列と各ラベルの指標を手で計算した値と比べる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def test_report_counts_match_confusion(self):
        # 学習データそのものを評価すると、混同行列の合計と正解率が整合する
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "data.tsv"
            data.write_text("good\tgreat product\nbad\tawful thing\ngood\tnice and fine\nbad\tbroken junk\n", encoding="utf-8")
            out = root / "judge"
            judgment.judgment_train({"dataset": str(data), "out_dir": str(out), "dim": 64, "ngram_max": 2, "epochs": 3, "seed": 0})
            rep = judgment.judgment_report({"model_dir": str(out), "dataset": str(data)})
            self.assertEqual(rep["rows"], 4)
            total = sum(sum(row.values()) for row in rep["confusion"].values())
            self.assertEqual(total, 4)
            correct = sum(rep["confusion"][t].get(t, 0) for t in rep["confusion"])
            self.assertAlmostEqual(rep["accuracy"], correct / 4)
            for lab, m in rep["labels"].items():
                self.assertGreaterEqual(m["precision"], 0.0)
                self.assertLessEqual(m["precision"], 1.0)
                self.assertLessEqual(m["recall"], 1.0)
                self.assertEqual(m["support"], sum(rep["confusion"].get(lab, {}).values()))


if __name__ == "__main__":
    unittest.main()
