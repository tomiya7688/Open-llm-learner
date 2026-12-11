#!/usr/bin/env python3
# img2txt（画像エンコーダと文章の GRU の接続）の試験: パッチ分け・学習・生成・成果物の形式の拒否。
# {"責務":{"Img2TxtTest":"パッチ分けの形、学習で損失が下がること、生成が動くこと、形式違いの拒否を確かめる"},
#  "処理":["パッチ分けの形と拒否を確かめる","小さな画像と説明文で学習し、損失の下がりを見る","生成と形式違いの拒否を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに成果物を書く"}}
import json
import math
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


def color(v):
    # 8×8 の一様な色（RGB）の画像
    return [[[v, 255 - v, 0] for _ in range(8)] for _ in range(8)]


class Img2TxtColorTest(unittest.TestCase):
    # {"責務":{"Img2TxtColorTest":"色（RGB）の画像の経路の試験"},
    #  "処理":["色のパッチ分けの形","色の学習・生成と成果物の channels","濃淡と色の混在の拒否"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def test_color_patchify_shape(self):
        # 8×8×3 の画像は 4×4×3 のパッチ 4 個（各 48 要素）になる
        p = img2txt.patchify(color(10), channels=3)
        self.assertEqual(tuple(p.shape), (4, 48))

    def test_image_channels_detects_color(self):
        self.assertEqual(img2txt.image_channels(color(1)), 3)
        self.assertEqual(img2txt.image_channels(image(1)), 1)

    def test_color_train_and_generate_round_trip(self):
        # 色の画像で学習し、成果物に channels=3 が残り、生成が動く
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data.json"
            data.write_text(json.dumps([{"pixels": color(10), "text": "red"}, {"pixels": color(200), "text": "blue"}]), encoding="utf-8")
            out = Path(tmp) / "model"
            res = img2txt.img2txt_train({"dataset": str(data), "out_dir": str(out), "steps": 2, "d_model": 8})
            self.assertEqual(res["channels"], 3)
            cfg = json.loads((out / "config.json").read_text(encoding="utf-8"))
            self.assertEqual(cfg["channels"], 3)
            gen = img2txt.img2txt_generate({"model_dir": str(out), "pixels": color(10), "max_new_tokens": 3})
            self.assertIn("text", gen)

    def test_mixed_color_and_gray_is_refused(self):
        # 濃淡と色を一つの学習に混ぜると ValueError
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data.json"
            data.write_text(json.dumps([{"pixels": image(1), "text": "a"}, {"pixels": color(1), "text": "b"}]), encoding="utf-8")
            with self.assertRaises(ValueError):
                img2txt.img2txt_train({"dataset": str(data), "out_dir": str(Path(tmp) / "m"), "steps": 1, "d_model": 8})

    def test_gray_model_rejects_color_image(self):
        # 濃淡の成果物に色の画像を渡すと ValueError
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data.json"
            data.write_text(json.dumps([{"pixels": image(1), "text": "a"}]), encoding="utf-8")
            out = Path(tmp) / "model"
            img2txt.img2txt_train({"dataset": str(data), "out_dir": str(out), "steps": 1, "d_model": 8})
            with self.assertRaises(ValueError):
                img2txt.img2txt_generate({"model_dir": str(out), "pixels": color(1), "max_new_tokens": 1})


class Img2TxtEvaluateTest(unittest.TestCase):
    # {"責務":{"Img2TxtEvaluateTest":"説明文の評価（平均負の対数尤度・困惑度）が学習の進みに従って下がることを確かめる"},
    #  "処理":["同じデータで学習の回数が少ない成果物と多い成果物を作る","評価の値が多い方で低く、困惑度は exp と一致することを見る"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def test_more_training_lowers_nll_and_perplexity_is_exp(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "data.json"
            data.write_text(json.dumps([{"pixels": image(10), "text": "dark"}, {"pixels": image(240), "text": "light"}]), encoding="utf-8")
            short, long_ = root / "short", root / "long"
            img2txt.img2txt_train({"dataset": str(data), "out_dir": str(short), "steps": 1, "d_model": 8, "seed": 0})
            img2txt.img2txt_train({"dataset": str(data), "out_dir": str(long_), "steps": 40, "d_model": 8, "seed": 0})
            a = img2txt.img2txt_evaluate({"model_dir": str(short), "dataset": str(data)})
            b = img2txt.img2txt_evaluate({"model_dir": str(long_), "dataset": str(data)})
            self.assertLess(b["nll_per_byte"], a["nll_per_byte"])
            self.assertAlmostEqual(b["perplexity"], math.exp(b["nll_per_byte"]), places=6)
            self.assertEqual(b["examples"], 2)


class Img2TxtSeedTypeTest(unittest.TestCase):
    # {"責務":{"Img2TxtSeedTypeTest":"seed の型違い（null・配列・真偽値）を InputError で拒否することを確かめる（U372）"},
    #  "処理":["型違いの seed を渡し、InputError になることを見る"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def test_seed_of_wrong_type_is_an_input_error(self):
        import trainer
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data.json"
            data.write_text(json.dumps([{"pixels": image(10), "text": "dark"}]), encoding="utf-8")
            for bad in (None, [0], True):
                with self.subTest(seed=bad), self.assertRaises(trainer.InputError):
                    img2txt.img2txt_train({"dataset": str(data), "out_dir": str(Path(tmp) / "o"), "seed": bad})


if __name__ == "__main__":
    unittest.main()
