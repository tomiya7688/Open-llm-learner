# Text CNN と CRF の保存→読込→判定の往復の試験。保存形式・重みの形・判定の一致と、読込み時の設定違いの拒否を確かめる。
# {"責務":{"module":"text_cnn と crf の成果物を小さな例で往復させ、判定の一致と設定違いの拒否を確かめる"}}
import json
import os
import tempfile
import unittest

import torch

import crf
import text_cnn as tc

CNN_ROWS = [
    ("sports", "the team won the match"),
    ("sports", "the player scored a goal"),
    ("food", "fresh bread and warm soup"),
    ("food", "the cake tastes sweet"),
]
CNN_EMB, CNN_FILTERS, CNN_WIDTHS = 8, 8, [2, 3]

# CRF の学習データ（文字 TAB ラベル、空行で文を区切る）
CRF_BLOCK = "a\tB\nb\tI\n\nc\tO\nd\tO\n\n"
CRF_REPEAT = 10


class TextCnnRoundTripTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダに学習データを書き、Text CNN を学習して保存する"},
    #  "処理":["ROWS を TSV に書く","text_cnn_train で保存する"],
    #  "副作用":{"ファイル":"一時フォルダ"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = os.path.join(self.tmp.name, "data.tsv")
        with open(self.data, "w", encoding="utf-8") as f:
            for label, text in CNN_ROWS:
                f.write(f"{label}\t{text}\n")
        self.out = os.path.join(self.tmp.name, "model")
        self.res = tc.text_cnn_train({"dataset": self.data, "out_dir": self.out, "emb": CNN_EMB, "filters": CNN_FILTERS, "widths": CNN_WIDTHS, "epochs": 5, "lr": 0.02, "seed": 0})

    # {"責務":{"tearDown":"一時フォルダを消す"}}
    def tearDown(self):
        self.tmp.cleanup()

    # {"責務":{"_read_json":"cnn.json を読み、中身の dict を返す"},"戻り値":"cnn.json の内容"}
    def _read_json(self):
        with open(os.path.join(self.out, "cnn.json"), encoding="utf-8") as f:
            return json.load(f)

    # {"責務":{"_write_json":"cnn.json を書き直す（設定違いを作るため）"},"引数":{"body":"書き込む dict"}}
    def _write_json(self, body):
        with open(os.path.join(self.out, "cnn.json"), "w", encoding="utf-8") as f:
            json.dump(body, f, ensure_ascii=False)

    # {"責務":{"test_saved_config_and_weight_shapes":"保存形式の config と、重みの項目の形が設定（語彙・埋め込み・畳み込み・ラベル）と一致することを確かめる"}}
    def test_saved_config_and_weight_shapes(self):
        body = self._read_json()
        self.assertEqual(set(body), {"format", "format_version", "labels", "vocab", "vocab_sha256", "emb", "filters", "widths"})
        self.assertEqual(body["format"], tc.FORMAT)
        self.assertEqual(body["format_version"], tc.FORMAT_VERSION)
        self.assertEqual(body["labels"], ["food", "sports"])
        self.assertEqual((body["emb"], body["filters"], body["widths"]), (CNN_EMB, CNN_FILTERS, CNN_WIDTHS))
        # 語彙は 2 から始まる番号（0 は埋め、1 は未知）で、学習データの文字と一致する
        chars = {ch for _, text in CNN_ROWS for ch in text}
        self.assertEqual(set(body["vocab"]), chars)
        self.assertEqual(sorted(body["vocab"].values()), list(range(2, len(chars) + 2)))
        # 重みの項目の形（語彙・埋め込み・畳み込みの幅・ラベル数から決まる）
        state = torch.load(os.path.join(self.out, "cnn.pt"), map_location="cpu", weights_only=True)
        self.assertEqual(tuple(state["embed.weight"].shape), (len(chars) + 2, CNN_EMB))
        for i, width in enumerate(CNN_WIDTHS):
            self.assertEqual(tuple(state[f"convs.{i}.weight"].shape), (CNN_FILTERS, CNN_EMB, width))
            self.assertEqual(tuple(state[f"convs.{i}.bias"].shape), (CNN_FILTERS,))
        self.assertEqual(tuple(state["out.weight"].shape), (len(body["labels"]), CNN_FILTERS * len(CNN_WIDTHS)))
        self.assertEqual(tuple(state["out.bias"].shape), (len(body["labels"]),))

    # {"責務":{"test_round_trip_judgments_match_training":"読み込んだモデルの判定（学習時の正解率・評価・判断の詳細）が、学習時の判定と一致することを確かめる"}}
    def test_round_trip_judgments_match_training(self):
        ev = tc.text_cnn_evaluate({"model_dir": self.out, "dataset": self.data})
        self.assertAlmostEqual(ev["accuracy"], self.res["train_accuracy"], places=9)
        rep = tc.text_cnn_report({"model_dir": self.out, "dataset": self.data})
        self.assertAlmostEqual(rep["accuracy"], ev["accuracy"], places=9)
        # 判定の op は、読み込んだモデルの予測ラベルと同じ（確率は 0 から 1 の間）
        model, cfg = tc.load_model(self.out)
        for _, text in CNN_ROWS:
            best, prob = tc._predict_ids(model, tc.encode(text, cfg["vocab"], max(cfg["widths"])))
            pred = tc.text_cnn_predict({"model_dir": self.out, "text": text})
            self.assertEqual(pred["label"], cfg["labels"][best])
            self.assertAlmostEqual(pred["probability"], prob, places=6)
            self.assertTrue(0.0 < pred["probability"] <= 1.0)

    # {"責務":{"test_format_mismatch_is_rejected":"形式名が違う時、読込みを ValueError で拒否することを確かめる（対照の試験）"}}
    def test_format_mismatch_is_rejected(self):
        body = self._read_json()
        body["format"] = "open-llm-learner.other"
        self._write_json(body)
        with self.assertRaises(ValueError):
            tc.load_model(self.out)

    # {"責務":{"test_structure_mismatch_is_rejected":"畳み込みの本数（構造）が保存された重みと違う時、読込みを ValueError で拒否することを確かめる"}}
    def test_structure_mismatch_is_rejected(self):
        body = self._read_json()
        body["filters"] = CNN_FILTERS // 2
        self._write_json(body)
        with self.assertRaises(ValueError):
            tc.load_model(self.out)

    # {"責務":{"test_vocab_size_mismatch_is_rejected":"語彙の大きさが保存された重みと違う時、読込みを ValueError で拒否することを確かめる"}}
    def test_vocab_size_mismatch_is_rejected(self):
        body = self._read_json()
        body["vocab"]["Z"] = max(body["vocab"].values()) + 1  # 語彙に文字を一つ足す
        self._write_json(body)
        with self.assertRaises(ValueError):
            tc.load_model(self.out)

    # {"責務":{"test_label_count_mismatch_is_rejected":"ラベルの数が保存された重みと違う時、読込みを ValueError で拒否することを確かめる"}}
    def test_label_count_mismatch_is_rejected(self):
        body = self._read_json()
        body["labels"] = body["labels"] + ["extra"]
        self._write_json(body)
        with self.assertRaises(ValueError):
            tc.load_model(self.out)


class CrfRoundTripTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダに系列データを書き、CRF を学習して保存する"},
    #  "処理":["系列データを TSV に書く","crf_train で保存する"],
    #  "副作用":{"ファイル":"一時フォルダ"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = os.path.join(self.tmp.name, "data.tsv")
        with open(self.data, "w", encoding="utf-8") as f:
            f.write(CRF_BLOCK * CRF_REPEAT)
        self.out = os.path.join(self.tmp.name, "model")
        self.res = crf.crf_train({"dataset": self.data, "out_dir": self.out, "epochs": 5, "lr": 0.2, "seed": 0})

    # {"責務":{"tearDown":"一時フォルダを消す"}}
    def tearDown(self):
        self.tmp.cleanup()

    # {"責務":{"_read_json":"crf.json を読み、中身の dict を返す"},"戻り値":"crf.json の内容"}
    def _read_json(self):
        with open(os.path.join(self.out, "crf.json"), encoding="utf-8") as f:
            return json.load(f)

    # {"責務":{"_write_json":"crf.json を書き直す（設定違いを作るため）"},"引数":{"body":"書き込む dict"}}
    def _write_json(self, body):
        with open(os.path.join(self.out, "crf.json"), "w", encoding="utf-8") as f:
            json.dump(body, f, ensure_ascii=False)

    # {"責務":{"test_saved_config_and_weight_shapes":"保存形式の config と、重み・遷移の形がラベル数と一致することを確かめる"}}
    def test_saved_config_and_weight_shapes(self):
        body = self._read_json()
        self.assertEqual(set(body), {"format", "format_version", "labels", "weights", "trans"})
        self.assertEqual(body["format"], crf.FORMAT)
        self.assertEqual(body["format_version"], crf.FORMAT_VERSION)
        self.assertEqual(body["labels"], ["B", "I", "O"])
        k = len(body["labels"])
        # 遷移は ラベル × ラベル の表
        self.assertEqual(len(body["trans"]), k)
        self.assertTrue(all(len(row) == k for row in body["trans"]))
        # 重みの各特徴は、ラベルの数だけの値を持つ。特徴名は学習データの文字の特徴と一致する
        for name, row in body["weights"].items():
            self.assertEqual(len(row), k, name)
        expected = set()
        for seq in [["a", "b"], ["c", "d"]]:
            for i in range(len(seq)):
                expected.update(crf.char_feats(seq, i))
        self.assertEqual(set(body["weights"]), expected)

    # {"責務":{"test_round_trip_judgments_match_training":"読み込んだ CRF の判定（学習時の正解率・評価・判断の詳細・予測）が一致することを確かめる"}}
    def test_round_trip_judgments_match_training(self):
        total = 4 * CRF_REPEAT
        ev = crf.crf_evaluate({"model_dir": self.out, "dataset": self.data})
        self.assertEqual(ev["chars"], total)
        self.assertAlmostEqual(ev["accuracy"], self.res["train_accuracy"], places=9)
        rep = crf.crf_report({"model_dir": self.out, "dataset": self.data})
        self.assertEqual(rep["rows"], total)
        self.assertAlmostEqual(rep["accuracy"], ev["accuracy"], places=9)
        # 予測 op は、読み込んだ分類器の復号と同じ（学習データで見た並びは B I）
        pred = crf.crf_predict({"model_dir": self.out, "text": "ab"})
        self.assertEqual(pred["labels"], ["B", "I"])
        self.assertEqual(len(crf.crf_predict({"model_dir": self.out, "text": "abcd"})["labels"]), 4)

    # {"責務":{"test_format_mismatch_is_rejected":"形式名が違う時、読込みを ValueError で拒否することを確かめる（対照の試験）"}}
    def test_format_mismatch_is_rejected(self):
        body = self._read_json()
        body["format_version"] = "999"
        self._write_json(body)
        with self.assertRaises(ValueError):
            crf.load(self.out)

    # {"責務":{"test_label_count_mismatch_is_rejected":"ラベルの数が保存された重み・遷移と違う時、読込みを ValueError で拒否することを確かめる"}}
    def test_label_count_mismatch_is_rejected(self):
        body = self._read_json()
        body["labels"] = body["labels"] + ["X"]
        self._write_json(body)
        with self.assertRaises(ValueError):
            crf.load(self.out)

    # {"責務":{"test_transition_shape_mismatch_is_rejected":"遷移の表の形がラベル数と違う時、読込みを ValueError で拒否することを確かめる"}}
    def test_transition_shape_mismatch_is_rejected(self):
        body = self._read_json()
        body["trans"] = body["trans"][:-1]  # 行を一つ削る
        self._write_json(body)
        with self.assertRaises(ValueError):
            crf.load(self.out)


if __name__ == "__main__":
    unittest.main()
