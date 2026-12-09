# 線形テキスト分類の試験。特徴・学習の再現性・保存と読込・不正入力・op の往復を確かめる。
# {"責務":{"module":"linear_text.py の学習・予測・評価と成果物を小さな例で確かめる"}}
import os
import tempfile
import unittest

import linear_text as lt

ROWS = [
    ("sports", "the team won the match"),
    ("sports", "the player scored a goal"),
    ("sports", "a great game and a win"),
    ("food", "fresh bread and warm soup"),
    ("food", "the cake tastes sweet"),
    ("food", "a bowl of rice and fish"),
]


class LinearTextTest(unittest.TestCase):
    # {"責務":{"test_features_are_hashed_into_range":"特徴の番号が次元の中に入り、回数が文字数に合うことを確かめる"}}
    def test_features_are_hashed_into_range(self):
        feats = lt.features("aa", 64, 1)
        self.assertTrue(all(0 <= h < 64 for h in feats))
        # 区切りの印を含めて 4 文字（\x02 a a \x03）の 1-gram の合計
        self.assertEqual(sum(feats.values()), 4)

    # {"責務":{"test_softmax_sums_to_one":"ソフトマックスの確率の和が 1 になることを確かめる"}}
    def test_softmax_sums_to_one(self):
        self.assertAlmostEqual(sum(lt.softmax([1.0, 2.0, 3.0])), 1.0, places=9)

    # {"責務":{"test_training_separates_classes":"学習データを正しく分けられることを確かめる"}}
    def test_training_separates_classes(self):
        labels, weights, bias = lt.train(ROWS, 256, 2, 30, 0.3, 0)
        model = (labels, weights, bias, 256, 2)
        # 学習データ（見たことのある文）は、正しいラベルに分けられること
        for label, text in ROWS:
            self.assertEqual(lt.predict_one(model, text)[0], label)

    # {"責務":{"test_training_is_reproducible":"同じ seed なら同じ重みになることを確かめる"}}
    def test_training_is_reproducible(self):
        a = lt.train(ROWS, 128, 2, 3, 0.1, 5)
        b = lt.train(ROWS, 128, 2, 3, 0.1, 5)
        self.assertEqual(a, b)

    # {"責務":{"test_round_trip_and_ops":"学習・保存・読込・予測・評価の op が往復することを確かめる"}}
    def test_round_trip_and_ops(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "data.tsv")
            with open(data, "w", encoding="utf-8") as f:
                for label, text in ROWS:
                    f.write(f"{label}\t{text}\n")
            out = os.path.join(tmp, "model")
            res = lt.linear_train({"dataset": data, "out_dir": out, "dim": 256, "ngram_max": 2, "epochs": 30, "lr": 0.3})
            self.assertGreaterEqual(res["train_accuracy"], 0.8)
            pred = lt.linear_predict({"model_dir": out, "text": "a goal and a win"})
            self.assertEqual(pred["label"], "sports")
            ev = lt.linear_evaluate({"model_dir": out, "dataset": data})
            self.assertEqual(ev["rows"], len(ROWS))
            rep = lt.linear_report({"model_dir": out, "dataset": data})
            self.assertEqual(rep["rows"], len(ROWS))
            self.assertIn("sports", rep["labels"])
            self.assertAlmostEqual(rep["accuracy"], ev["accuracy"], places=9)
            total = sum(sum(row.values()) for row in rep["confusion"].values())
            self.assertEqual(total, len(ROWS))

    # {"責務":{"test_invalid_inputs":"不正な設定・データ・成果物を ValueError にすることを確かめる"}}
    def test_invalid_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_rows = os.path.join(tmp, "bad.tsv")
            with open(bad_rows, "w", encoding="utf-8") as f:
                f.write("no tab here\n")
            base = {"dataset": bad_rows, "out_dir": os.path.join(tmp, "m")}
            with self.assertRaises(ValueError):
                lt.linear_train(base)
            with self.assertRaises(ValueError):
                lt.linear_train({"dataset": bad_rows, "out_dir": tmp, "dim": 3})
            with self.assertRaises(ValueError):
                lt.linear_train({"dataset": bad_rows, "out_dir": tmp, "lr": 0})
            with self.assertRaises(ValueError):
                lt.load(tmp)


if __name__ == "__main__":
    unittest.main()
