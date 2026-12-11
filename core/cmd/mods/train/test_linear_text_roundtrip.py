# 線形テキスト分類（linear_text）の往復の試験。学習→保存→読込→判定が一致し、保存形式の config と重みの項目まで確かめる。
# {"責務":{"module":"linear_text の学習・linear.json の保存・読込・予測が、メモリ上の結果と一致することを小さな例で確かめる"}}
import json
import math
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

# 試験で使う設定（学習の結果が seed と設定だけで決まるように固定する）
DIM = 256
NGRAM_MAX = 2
EPOCHS = 30
LR = 0.3
SEED = 0

# 保存形式（linear.json）の項目。recipe_id を指定しない時は recipe_catalog を含まない。
CONFIG_KEYS = {"format", "format_version", "labels", "dim", "ngram_max", "bias", "weights"}


class LinearTextRoundTripTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダにデータを書き、学習して保存する。メモリ上の学習結果も同じ設定で求める"},
    #  "処理":["ROWS を TSV に書く","linear_train で保存する","同じ設定の lt.train でメモリ上の結果を求める"],
    #  "副作用":{"ファイル":"一時フォルダ"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = os.path.join(self.tmp.name, "data.tsv")
        with open(self.data, "w", encoding="utf-8") as f:
            for label, text in ROWS:
                f.write(f"{label}\t{text}\n")
        self.out = os.path.join(self.tmp.name, "model")
        self.res = lt.linear_train({"dataset": self.data, "out_dir": self.out, "dim": DIM, "ngram_max": NGRAM_MAX, "epochs": EPOCHS, "lr": LR, "seed": SEED})
        self.mem_labels, self.mem_weights, self.mem_bias = lt.train(ROWS, DIM, NGRAM_MAX, EPOCHS, LR, SEED)
        self.mem_model = (self.mem_labels, self.mem_weights, self.mem_bias, DIM, NGRAM_MAX)

    # {"責務":{"tearDown":"一時フォルダを消す"}}
    def tearDown(self):
        self.tmp.cleanup()

    # {"責務":{"_read_saved":"保存された linear.json を読み、中身の dict を返す"},"戻り値":"linear.json の内容"}
    def _read_saved(self):
        with open(os.path.join(self.out, "linear.json"), encoding="utf-8") as f:
            return json.load(f)

    # {"責務":{"test_saved_config_matches_request":"保存形式の config（形式名・版・ラベル・次元・n-gram 最大長）が設定と一致することを確かめる"}}
    def test_saved_config_matches_request(self):
        body = self._read_saved()
        self.assertEqual(set(body), CONFIG_KEYS)
        self.assertEqual(body["format"], lt.FORMAT)
        self.assertEqual(body["format_version"], lt.FORMAT_VERSION)
        self.assertEqual(body["labels"], ["food", "sports"])
        self.assertEqual(body["dim"], DIM)
        self.assertEqual(body["ngram_max"], NGRAM_MAX)
        self.assertEqual(self.res["labels"], 2)

    # {"責務":{"test_saved_weights_match_training":"保存された重みとバイアスが、同じ設定の学習結果と一致し、形が次元・ラベル数に合うことを確かめる"}}
    def test_saved_weights_match_training(self):
        body = self._read_saved()
        # 重みは クラス × 次元 の表。行ごとに次元の数だけ、有限の数が並ぶこと
        self.assertEqual(len(body["weights"]), len(body["labels"]))
        for row in body["weights"]:
            self.assertEqual(len(row), DIM)
            self.assertTrue(all(isinstance(v, float) and math.isfinite(v) for v in row))
        # バイアスは クラスごとに 1 つ
        self.assertEqual(len(body["bias"]), len(body["labels"]))
        # 学習は行われている（全部 0 のままではない）
        self.assertTrue(any(v != 0.0 for row in body["weights"] for v in row))
        # JSON に書いて読み直しても、値がメモリ上の学習結果と完全に一致する
        self.assertEqual(body["weights"], self.mem_weights)
        self.assertEqual(body["bias"], self.mem_bias)

    # {"責務":{"test_load_returns_saved_values":"lt.load が、保存した config と重みを同じ値で返すことを確かめる"}}
    def test_load_returns_saved_values(self):
        labels, weights, bias, dim, ngram_max = lt.load(self.out)
        self.assertEqual(labels, self.mem_labels)
        self.assertEqual(weights, self.mem_weights)
        self.assertEqual(bias, self.mem_bias)
        self.assertEqual(dim, DIM)
        self.assertEqual(ngram_max, NGRAM_MAX)

    # {"責務":{"test_predictions_match_in_memory_model":"読み込んだ分類器の判定（ラベルと確率）が、メモリ上の分類器と全ての行で一致することを確かめる"}}
    def test_predictions_match_in_memory_model(self):
        loaded = lt.load(self.out)
        for _, text in ROWS:
            self.assertEqual(lt.predict_one(loaded, text), lt.predict_one(self.mem_model, text))

    # {"責務":{"test_ops_agree_with_loaded_model":"op の予測・評価・学習の正解率が、読み込んだ分類器の判定と一致することを確かめる"}}
    def test_ops_agree_with_loaded_model(self):
        loaded = lt.load(self.out)
        correct = sum(1 for label, text in ROWS if lt.predict_one(loaded, text)[0] == label)
        expected_accuracy = correct / len(ROWS)
        # 学習 op の正解率は、保存後に読み込んだ分類器の正解率と一致する
        self.assertAlmostEqual(self.res["train_accuracy"], expected_accuracy, places=9)
        ev = lt.linear_evaluate({"model_dir": self.out, "dataset": self.data})
        self.assertAlmostEqual(ev["accuracy"], expected_accuracy, places=9)
        # 予測 op は、読み込んだ分類器のラベルと確率をそのまま返す
        for _, text in ROWS:
            label, prob = lt.predict_one(loaded, text)
            pred = lt.linear_predict({"model_dir": self.out, "text": text})
            self.assertEqual(pred["label"], label)
            self.assertAlmostEqual(pred["probability"], prob, places=12)

    # {"責務":{"test_config_mismatch_is_rejected":"保存された重みの次元が config と合わない時、読込みを ValueError で拒否することを確かめる"}}
    def test_config_mismatch_is_rejected(self):
        body = self._read_saved()
        body["dim"] = DIM // 2  # 重みの行の長さと合わない
        with open(os.path.join(self.out, "linear.json"), "w", encoding="utf-8") as f:
            json.dump(body, f)
        with self.assertRaises(ValueError):
            lt.load(self.out)


if __name__ == "__main__":
    unittest.main()
