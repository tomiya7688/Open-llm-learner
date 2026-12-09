# vit_features op の試験（U184）。小さな ViT を一時フォルダに作り、ネットワークなしで読んで確かめる。
# {"責務":{"module":"ローカルの ViT の特徴の形・決定性・入力の拒否を確かめる"},
#  "処理":["ViT の設定を小さくして一時フォルダに保存する","濃淡と色の画像で特徴の形を確かめる","不正な入力を ValueError で拒否することを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに書く"}
import os
import tempfile
import unittest

import torch
from transformers import ViTConfig, ViTModel

import vit_encoder

SIZE, PATCH, DIM = 32, 8, 16


def make_tiny_vit(folder):
    # 一辺 32・パッチ 8・次元 16 の小さな ViT を、一時フォルダへ保存する
    torch.manual_seed(0)
    cfg = ViTConfig(image_size=SIZE, patch_size=PATCH, hidden_size=DIM, num_hidden_layers=1,
                    num_attention_heads=2, intermediate_size=32)
    ViTModel(cfg).save_pretrained(folder)


class VitFeaturesTest(unittest.TestCase):
    # 特徴の形（トークン数は (32/8)^2 + 1 = 17、次元は 16）と、入力の拒否を確かめる

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = os.path.join(cls.tmp.name, "vit")
        make_tiny_vit(cls.dir)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def gray(self, h=8, w=8):
        return [[(r * w + c) % 256 for c in range(w)] for r in range(h)]

    def test_gray_image_gives_tokens_and_dim(self):
        out = vit_encoder.vit_features({"model_dir": self.dir, "pixels": self.gray()})
        self.assertEqual(out["tokens"], 17)
        self.assertEqual(out["dim"], DIM)
        self.assertEqual(len(out["features"]), 17)
        self.assertEqual(len(out["features"][0]), DIM)

    def test_color_image_is_accepted(self):
        px = [[[r, c, 0] for c in range(8)] for r in range(8)]
        out = vit_encoder.vit_features({"model_dir": self.dir, "pixels": px})
        self.assertEqual(out["tokens"], 17)

    def test_same_input_gives_same_features(self):
        a = vit_encoder.vit_features({"model_dir": self.dir, "pixels": self.gray()})
        b = vit_encoder.vit_features({"model_dir": self.dir, "pixels": self.gray()})
        self.assertEqual(a, b)

    def test_bad_inputs_are_refused(self):
        cases = [
            ({"model_dir": "", "pixels": self.gray()}, "model_dir は空でない文字列"),
            ({"model_dir": os.path.join(self.tmp.name, "none"), "pixels": self.gray()}, "見つかりません"),
            ({"model_dir": self.dir, "pixels": []}, "行の配列"),
            ({"model_dir": self.dir, "pixels": [[1, 2], [3]]}, "二次元配列"),
            ({"model_dir": self.dir, "pixels": [[[1, 2]]]}, "H×W×3"),
        ]
        for req, msg in cases:
            with self.subTest(msg=msg):
                with self.assertRaisesRegex(ValueError, msg):
                    vit_encoder.vit_features(req)

    def test_too_many_pixels_are_refused(self):
        big = [[0] * 513 for _ in range(513)]
        with self.assertRaisesRegex(ValueError, "画素数"):
            vit_encoder.vit_features({"model_dir": self.dir, "pixels": big})

    def test_non_vit_folder_is_refused(self):
        empty = os.path.join(self.tmp.name, "empty")
        os.makedirs(empty)
        with self.assertRaisesRegex(ValueError, "ViT を読めません"):
            vit_encoder.vit_features({"model_dir": empty, "pixels": self.gray()})


if __name__ == "__main__":
    unittest.main()
