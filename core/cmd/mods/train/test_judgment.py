#!/usr/bin/env python3
# 判断 Task の試験: Task と Capability の矛盾の拒否（段階 1）と、判断ラベルの学習時の集合への所属（段階 2）。
# {"責務":{"JudgmentTest":"矛盾の拒否と、判断ラベルが学習時のラベル集合に入ることを確かめる"},
#  "処理":["Task と Runtime の組み合わせを試す","線形分類を小さく学習し、予測がラベル集合に入ることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに学習の成果物を書く"}}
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


if __name__ == "__main__":
    unittest.main()
