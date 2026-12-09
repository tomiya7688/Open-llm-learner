# img2txt の ViT の経路を確かめる（U185）。小さな ViT（ネットワークなし）を凍結し、学習・生成・評価・拒否を試す。
# {"責務":{"module":"encoder=vit の学習と成果物、生成と評価、誤った指定の拒否を確かめる"},
#  "処理":["小さな ViT を一時フォルダに作る","ViT の特徴を入口にして学習し、成果物の情報を確かめる","生成と評価が動き、誤った指定は ValueError になることを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに書く"}
import json
import os
import tempfile
import unittest

import torch

import img2txt
from test_vit_encoder import make_tiny_vit


def gray(v):
    return [[(v + r * 8 + c) % 256 for c in range(8)] for r in range(8)]


class Img2TxtViTTest(unittest.TestCase):
    # ViT を凍結して使う img2txt の経路（学習の成果物、生成、評価、拒否）

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.vit = os.path.join(cls.tmp.name, "vit")
        make_tiny_vit(cls.vit)
        cls.data = os.path.join(cls.tmp.name, "data.json")
        with open(cls.data, "w", encoding="utf-8") as f:
            json.dump([{"pixels": gray(0), "text": "cat"}, {"pixels": gray(9), "text": "dog"}], f)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def train(self, name, **extra):
        out = os.path.join(self.tmp.name, name)
        req = {"dataset": self.data, "out_dir": out, "d_model": 8, "steps": 2, "encoder": "vit",
               "vit_dir": self.vit}
        req.update(extra)
        return out, img2txt.img2txt_train(req)

    def test_vit_artifact_records_the_encoder(self):
        out, res = self.train("v")
        self.assertEqual(res["encoder"], "vit")
        with open(os.path.join(out, "config.json"), encoding="utf-8") as f:
            cfg = json.load(f)
        self.assertEqual(cfg["encoder"], "vit")
        self.assertEqual(cfg["vit_dim"], 16)
        self.assertEqual(cfg["vit_dir"], self.vit)

    def test_vit_weights_are_not_in_the_model_file(self):
        # 凍結した ViT は model.pt に入らない（学習するのは img2txt の部分だけ）
        out, _ = self.train("w")
        state = torch.load(os.path.join(out, "model.pt"), map_location="cpu", weights_only=True)
        self.assertTrue(all(k.split(".")[0] in ("patch_proj", "emb", "gru", "head") for k in state))

    def test_generate_and_evaluate_work(self):
        out, _ = self.train("g")
        res = img2txt.img2txt_generate({"model_dir": out, "pixels": gray(0), "max_new_tokens": 3})
        self.assertIsInstance(res["text"], str)
        ev = img2txt.img2txt_evaluate({"model_dir": out, "dataset": self.data})
        self.assertEqual(ev["examples"], 2)
        self.assertGreater(ev["perplexity"], 1.0)

    def test_bad_encoder_options_are_refused(self):
        with self.assertRaisesRegex(ValueError, "linear か vit"):
            self.train("b1", encoder="xx")
        with self.assertRaisesRegex(ValueError, "vit_dir"):
            self.train("b2", vit_dir=None)

    def test_tampered_encoder_is_refused_on_load(self):
        out, _ = self.train("t")
        path = os.path.join(out, "config.json")
        with open(path, encoding="utf-8") as f:
            cfg = json.load(f)
        cfg["encoder"] = "xx"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cfg, f)
        with self.assertRaisesRegex(ValueError, "encoder が不正"):
            img2txt.img2txt_generate({"model_dir": out, "pixels": gray(0)})


if __name__ == "__main__":
    unittest.main()
