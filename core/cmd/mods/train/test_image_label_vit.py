# 画像分類に ViT の特徴を使う経路の試験（U188）。小さな ViT（ネットワークなし）を凍結して使う。
# {"責務":{"module":"encoder=vit の画像分類の学習・予測・評価と、誤った指定の拒否を確かめる"},
#  "処理":["小さな ViT を一時フォルダに作る","ViT の特徴で 2 ラベルを学習する","予測・評価・成果物の情報を確かめ、誤った指定を拒否する"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに書く"}
import json
import os
import tempfile
import unittest

import image_label
from test_vit_encoder import make_tiny_vit


def bright(v):
    return [[min(255, v + r * 4 + c) for c in range(8)] for r in range(8)]


class ImageLabelViTTest(unittest.TestCase):
    # 明るい画像と暗い画像を、ViT の特徴で分ける（学習・予測・評価の往復）

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.vit = os.path.join(cls.tmp.name, "vit")
        make_tiny_vit(cls.vit)
        cls.data = os.path.join(cls.tmp.name, "data.json")
        rows = [{"pixels": bright(200), "label": "light"}, {"pixels": bright(210), "label": "light"},
                {"pixels": bright(0), "label": "dark"}, {"pixels": bright(10), "label": "dark"}]
        with open(cls.data, "w", encoding="utf-8") as f:
            json.dump(rows, f)
        cls.out = os.path.join(cls.tmp.name, "out")
        cls.res = image_label.image_label_train({"dataset": cls.data, "out_dir": cls.out, "steps": 50,
                                                 "encoder": "vit", "vit_dir": cls.vit})

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_training_records_the_encoder(self):
        self.assertEqual(self.res["labels"], 2)
        with open(os.path.join(self.out, "config.json"), encoding="utf-8") as f:
            cfg = json.load(f)
        self.assertEqual(cfg["encoder"], "vit")
        self.assertEqual(cfg["vit_dir"], self.vit)

    def test_predict_returns_a_known_label(self):
        out = image_label.image_label_predict({"model_dir": self.out, "pixels": bright(5)})
        self.assertIn(out["label"], ["light", "dark"])
        self.assertGreater(out["probability"], 0.0)

    def test_evaluate_runs_with_the_same_encoder(self):
        out = image_label.image_label_evaluate({"model_dir": self.out, "dataset": self.data})
        self.assertEqual(out["rows"], 4)
        self.assertGreaterEqual(out["accuracy"], 0.0)

    def test_bad_encoder_is_refused(self):
        with self.assertRaisesRegex(ValueError, "linear か vit"):
            image_label.image_label_train({"dataset": self.data, "out_dir": self.tmp.name, "encoder": "xx"})
        with self.assertRaisesRegex(ValueError, "vit_dir"):
            image_label.image_label_train({"dataset": self.data, "out_dir": self.tmp.name, "encoder": "vit"})


if __name__ == "__main__":
    unittest.main()
