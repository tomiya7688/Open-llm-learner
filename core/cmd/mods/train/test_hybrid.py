# Hybrid（CNN → GRU）の試験。学習・保存と読込・予測・評価・不正入力を確かめる。
# {"責務":{"module":"hybrid.py の学習と成果物の往復を小さな例で確かめる"}}
import os
import tempfile
import unittest

import hybrid


class HybridTest(unittest.TestCase):
    # {"責務":{"test_round_trip":"学習・保存・予測・評価が往復し、学習データを概ね正しく分けることを確かめる"}}
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "data.tsv")
            with open(data, "w", encoding="utf-8") as f:
                for _ in range(6):
                    f.write("sports\tthe team won the match\n")
                    f.write("food\tfresh bread and warm soup\n")
            out = os.path.join(tmp, "model")
            res = hybrid.hybrid_train({"dataset": data, "out_dir": out, "emb": 8, "filters": 8, "hidden": 8, "epochs": 20, "lr": 0.02})
            self.assertGreaterEqual(res["train_accuracy"], 0.9)
            pred = hybrid.hybrid_predict({"model_dir": out, "text": "fresh bread and warm soup"})
            self.assertEqual(pred["label"], "food")
            ev = hybrid.hybrid_evaluate({"model_dir": out, "dataset": data})
            self.assertEqual(ev["rows"], 12)

    # {"責務":{"test_invalid_inputs":"不正な設定・成果物を ValueError にすることを確かめる"}}
    def test_invalid_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "data.tsv")
            with open(data, "w", encoding="utf-8") as f:
                f.write("a\tb\n")
            with self.assertRaises(ValueError):
                hybrid.hybrid_train({"dataset": data, "out_dir": tmp, "hidden": 0})
            with self.assertRaises(ValueError):
                hybrid.load_hybrid(tmp)
            with self.assertRaises(ValueError):
                hybrid.hybrid_predict({"model_dir": tmp, "text": ""})


class HybridReportTest(unittest.TestCase):
    # {"責務":{"HybridReportTest":"Hybrid の判断の詳細が正解率と整合し、学習データの二つのラベルを当てることを確かめる"},
    #  "処理":["学習して詳細を読む","混同行列の合計と正解率を確かめる"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def test_report_matches_accuracy_and_labels(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "data.tsv")
            with open(data, "w", encoding="utf-8") as f:
                for _ in range(6):
                    f.write("sports\tthe team won the match\n")
                    f.write("food\tfresh bread and warm soup\n")
            out = os.path.join(tmp, "model")
            hybrid.hybrid_train({"dataset": data, "out_dir": out, "emb": 8, "filters": 8, "hidden": 8, "epochs": 20, "lr": 0.02})
            rep = hybrid.hybrid_report({"model_dir": out, "dataset": data})
            self.assertEqual(rep["rows"], 12)
            correct = sum(rep["confusion"][t].get(t, 0) for t in rep["confusion"])
            self.assertAlmostEqual(rep["accuracy"], correct / 12)
            self.assertEqual(set(rep["labels"]), {"sports", "food"})


if __name__ == "__main__":
    unittest.main()
