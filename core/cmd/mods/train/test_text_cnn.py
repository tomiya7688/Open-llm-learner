# Text CNN の試験。学習・保存と読込・予測・評価・不正入力を確かめる。
# {"責務":{"module":"text_cnn.py の学習と成果物の往復を小さな例で確かめる"}}
import os
import tempfile
import unittest

import text_cnn as tc

ROWS = [
    ("sports", "the team won the match"),
    ("sports", "the player scored a goal"),
    ("food", "fresh bread and warm soup"),
    ("food", "the cake tastes sweet"),
]


class TextCNNTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダに学習データを書く"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = os.path.join(self.tmp.name, "data.tsv")
        with open(self.data, "w", encoding="utf-8") as f:
            for label, text in ROWS:
                f.write(f"{label}\t{text}\n")
        self.out = os.path.join(self.tmp.name, "model")

    # {"責務":{"tearDown":"一時フォルダを消す"}}
    def tearDown(self):
        self.tmp.cleanup()

    # {"責務":{"test_encode_pads_and_truncates":"文の番号化が、未知の文字を 1 にし、最低の長さまで 0 で埋めることを確かめる"}}
    def test_encode_pads_and_truncates(self):
        self.assertEqual(tc.encode("ab", {"a": 2}, 4), [2, 1, 0, 0])
        self.assertEqual(len(tc.encode("x" * 1000, {}, 3)), tc.MAX_LEN)

    # {"責務":{"test_train_predict_evaluate_round_trip":"学習・保存・予測・評価が往復し、学習データを概ね正しく分けることを確かめる"}}
    def test_train_predict_evaluate_round_trip(self):
        res = tc.text_cnn_train({"dataset": self.data, "out_dir": self.out, "emb": 8, "filters": 8, "widths": [2, 3], "epochs": 30, "lr": 0.02})
        self.assertGreaterEqual(res["train_accuracy"], 0.75)
        pred = tc.text_cnn_predict({"model_dir": self.out, "text": "the team won the match"})
        self.assertIn(pred["label"], {"sports", "food"})
        self.assertGreater(pred["probability"], 0.0)
        ev = tc.text_cnn_evaluate({"model_dir": self.out, "dataset": self.data})
        self.assertEqual(ev["rows"], len(ROWS))

    # {"責務":{"test_invalid_inputs":"不正な設定・データ・成果物を ValueError にすることを確かめる"}}
    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            tc.text_cnn_train({"dataset": self.data, "out_dir": self.out, "emb": 2})
        with self.assertRaises(ValueError):
            tc.text_cnn_train({"dataset": self.data, "out_dir": self.out, "widths": []})
        with self.assertRaises(ValueError):
            tc.text_cnn_train({"dataset": self.data, "out_dir": self.out, "lr": 0})
        with self.assertRaises(ValueError):
            tc.load_model(self.out)

    # {"責務":{"test_vocab_swap_rejected_and_legacy_loads":"語彙の番号の入れ替えを読込みで拒否し、ハッシュの無い古い成果物は読めることを確かめる"},
    #  "処理":["学習して cnn.json にハッシュが入ることを確かめる","同じ大きさのまま二つの文字の番号を入れ替えると ValueError","ハッシュを消した成果物は従来どおり読める"]}
    def test_vocab_swap_rejected_and_legacy_loads(self):
        import json
        tc.text_cnn_train({"dataset": self.data, "out_dir": self.out, "emb": 8, "filters": 8, "widths": [2], "epochs": 1})
        path = os.path.join(self.out, "cnn.json")
        with open(path, encoding="utf-8") as f:
            cfg = json.load(f)
        self.assertEqual(cfg["vocab_sha256"], tc.vocab_digest(cfg["vocab"]))
        tc.load_model(self.out)  # そのままなら読める
        legacy = dict(cfg)
        del legacy["vocab_sha256"]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(legacy, f, ensure_ascii=False)
        tc.load_model(self.out)  # 古い成果物（ハッシュ無し）は読める
        swapped = dict(cfg)
        a, b = sorted(cfg["vocab"])[:2]
        swapped["vocab"] = dict(cfg["vocab"], **{a: cfg["vocab"][b], b: cfg["vocab"][a]})
        with open(path, "w", encoding="utf-8") as f:
            json.dump(swapped, f, ensure_ascii=False)
        with self.assertRaises(ValueError):
            tc.load_model(self.out)


class TextCnnReportTest(unittest.TestCase):
    # {"責務":{"TextCnnReportTest":"Text CNN の判断の詳細が正解率と整合することを確かめる"},
    #  "処理":["学習して詳細を読む","混同行列の合計と正解率を確かめる"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def test_report_matches_accuracy(self):
        import tempfile as _tf
        from pathlib import Path as _P
        with _tf.TemporaryDirectory() as tmp:
            root = _P(tmp)
            data = root / "d.tsv"
            data.write_text("sports\tthe team won the match\nfood\tbake the bread with salt\nsports\tthe player scored a goal\nfood\tcook the soup and rice\n", encoding="utf-8")
            out = root / "m"
            tc.text_cnn_train({"dataset": str(data), "out_dir": str(out), "emb": 8, "filters": 8, "widths": [2, 3], "epochs": 20, "lr": 0.02})
            rep = tc.text_cnn_report({"model_dir": str(out), "dataset": str(data)})
            self.assertEqual(rep["rows"], 4)
            correct = sum(rep["confusion"][t].get(t, 0) for t in rep["confusion"])
            self.assertAlmostEqual(rep["accuracy"], correct / 4)


if __name__ == "__main__":
    unittest.main()
