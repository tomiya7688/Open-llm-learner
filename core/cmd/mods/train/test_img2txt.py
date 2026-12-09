#!/usr/bin/env python3
# img2txt（画像エンコーダと文章の GRU の接続）の試験: パッチ分け・学習・生成・成果物の形式の拒否。
# {"責務":{"Img2TxtTest":"パッチ分けの形、学習で損失が下がること、生成が動くこと、形式違いの拒否を確かめる"},
#  "処理":["パッチ分けの形と拒否を確かめる","小さな画像と説明文で学習し、損失の下がりを見る","生成と形式違いの拒否を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに成果物を書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import img2txt  # noqa: E402


def image(v):
    # 8×8 の一様な濃淡の画像
    return [[v] * 8 for _ in range(8)]


class Img2TxtTest(unittest.TestCase):
    # {"責務":{"Img2TxtTest":"画像から説明文を作る経路の試験"},
    #  "処理":["パッチ分け","学習・生成","拒否"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def test_patchify_shape(self):
        # 8×8 の画像は 4×4 のパッチ 4 個（各 16 要素）になる
        p = img2txt.patchify(image(128))
        self.assertEqual(tuple(p.shape), (4, 16))

    def test_patchify_rejects_bad_sizes(self):
        # 縦横が 4 の倍数でない・二次元でない画像は拒否
        with self.assertRaises(ValueError):
            img2txt.patchify(image(0)[:6])
        with self.assertRaises(ValueError):
            img2txt.patchify([1, 2, 3])

    def test_training_lowers_loss_and_generation_runs(self):
        # 学習を長くすると損失が下がり、生成は文字列を返す
        with tempfile.TemporaryDirectory() as root:
            data = Path(root) / "data.json"
            data.write_text(json.dumps([{"pixels": image(0), "text": "dark"},
                                        {"pixels": image(255), "text": "light"}]), encoding="utf-8")
            short = img2txt.img2txt_train({"dataset": str(data), "out_dir": str(Path(root) / "a"),
                                           "d_model": 16, "steps": 1, "seed": 0})
            long = img2txt.img2txt_train({"dataset": str(data), "out_dir": str(Path(root) / "b"),
                                          "d_model": 16, "steps": 40, "seed": 0})
            self.assertLess(long["final_loss"], short["final_loss"])
            res = img2txt.img2txt_generate({"model_dir": str(Path(root) / "b"), "pixels": image(0),
                                            "max_new_tokens": 4})
            self.assertIsInstance(res["text"], str)

    def test_wrong_format_is_rejected(self):
        # 形式名が違う成果物の生成は拒否
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "config.json").write_text(json.dumps({"format": "other", "format_version": "1", "d_model": 8}), encoding="utf-8")
            with self.assertRaises(ValueError):
                img2txt.img2txt_generate({"model_dir": root, "pixels": image(0)})

    def test_bad_hyperparameters_are_rejected(self):
        # d_model が範囲外、steps が 0 は拒否
        with tempfile.TemporaryDirectory() as root:
            data = Path(root) / "data.json"
            data.write_text(json.dumps([{"pixels": image(0), "text": "x"}]), encoding="utf-8")
            with self.assertRaises(ValueError):
                img2txt.img2txt_train({"dataset": str(data), "out_dir": root, "d_model": 4})
            with self.assertRaises(ValueError):
                img2txt.img2txt_train({"dataset": str(data), "out_dir": root, "steps": 0})


if __name__ == "__main__":
    unittest.main()
