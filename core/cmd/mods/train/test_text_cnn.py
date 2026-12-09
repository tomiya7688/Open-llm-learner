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


if __name__ == "__main__":
    unittest.main()
