#!/usr/bin/env python3
# 画像分類（image_label）の試験: 格子への平均、学習と予測、ラベルの検査、形式違いと画像の誤りの拒否。
# {"責務":{"ImageLabelTest":"画像入力の判断が、学習・予測・評価で動き、誤りを拒否することを確かめる"},
#  "処理":["特徴の長さが画像の大きさによらず一定か確かめる","明るい画像と暗い画像を学習し、予測が当たるか確かめる","誤った入力を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに成果物を書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import image_label  # noqa: E402


def gray(v, size=8):
    return [[v] * size for _ in range(size)]


class ImageLabelTest(unittest.TestCase):
    # {"責務":{"ImageLabelTest":"画像分類の経路を確かめる"},
    #  "処理":["特徴の形","学習・予測・評価","誤りの拒否"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def test_feature_length_is_fixed_for_any_size(self):
        # 8×8 でも 12×12 でも、4×4 の格子に平均されるので特徴は 16 個
        self.assertEqual(tuple(image_label.features(gray(10, 8), 1).shape), (16,))
        self.assertEqual(tuple(image_label.features(gray(10, 12), 1).shape), (16,))

    def test_learns_dark_versus_light_and_predicts(self):
        # 暗い画像を dark、明るい画像を light にして学習し、新しい画像で当たる
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "img.json"
            rows = [{"pixels": gray(20), "label": "dark"}, {"pixels": gray(30), "label": "dark"},
                    {"pixels": gray(230), "label": "light"}, {"pixels": gray(250), "label": "light"}]
            data.write_text(json.dumps(rows), encoding="utf-8")
            out = root / "m"
            res = image_label.image_label_train({"dataset": str(data), "out_dir": str(out), "steps": 300, "seed": 0})
            self.assertEqual(res["labels"], 2)
            self.assertEqual(image_label.image_label_predict({"model_dir": str(out), "pixels": gray(25)})["label"], "dark")
            self.assertEqual(image_label.image_label_predict({"model_dir": str(out), "pixels": gray(240)})["label"], "light")
            ev = image_label.image_label_evaluate({"model_dir": str(out), "dataset": str(data)})
            self.assertEqual(ev["accuracy"], 1.0)

    def test_single_label_and_mixed_channels_are_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            one = root / "one.json"
            one.write_text(json.dumps([{"pixels": gray(1), "label": "a"}, {"pixels": gray(2), "label": "a"}]), encoding="utf-8")
            with self.assertRaises(ValueError):
                image_label.image_label_train({"dataset": str(one), "out_dir": str(root / "x"), "steps": 1})
            color = [[[0, 0, 0] for _ in range(8)] for _ in range(8)]
            mix = root / "mix.json"
            mix.write_text(json.dumps([{"pixels": gray(1), "label": "a"}, {"pixels": color, "label": "b"}]), encoding="utf-8")
            with self.assertRaises(ValueError):
                image_label.image_label_train({"dataset": str(mix), "out_dir": str(root / "y"), "steps": 1})

    def test_format_mismatch_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "img.json"
            data.write_text(json.dumps([{"pixels": gray(1), "label": "a"}, {"pixels": gray(9), "label": "b"}]), encoding="utf-8")
            out = root / "m"
            image_label.image_label_train({"dataset": str(data), "out_dir": str(out), "steps": 2})
            cfg = json.loads((out / "config.json").read_text(encoding="utf-8"))
            cfg["format"] = "other"
            (out / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
            with self.assertRaises(ValueError):
                image_label.image_label_predict({"model_dir": str(out), "pixels": gray(1)})


class ImageLabelRuntimeTest(unittest.TestCase):
    # {"責務":{"ImageLabelRuntimeTest":"画像分類の Task が image-label の Capability と結ばれ、照合を通す予測が改ざんを拒否することを確かめる"},
    #  "処理":["画像入力と label 出力の Task を image-label の Capability と照らす","manifest を書いた成果物の改ざんを拒否する"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def test_image_task_matches_the_image_label_runtime(self):
        import judgment
        self.assertTrue(judgment.check_task({"input": "image", "output": "label"}, "image-label"))

    def test_tampered_image_label_weights_are_refused(self):
        import trainer
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "img.json"
            data.write_text(json.dumps([{"pixels": gray(20), "label": "dark"}, {"pixels": gray(240), "label": "light"}]), encoding="utf-8")
            out = root / "m"
            image_label.image_label_train({"dataset": str(data), "out_dir": str(out), "steps": 5})
            trainer.export_manifest({"model_dir": str(out), "out_path": str(out / "manifest.json")})
            ok = trainer.runtime_image_label_predict({"model_dir": str(out), "pixels": gray(20)})
            self.assertIn(ok["label"], ("dark", "light"))
            with open(out / "model.pt", "ab") as f:
                f.write(b"x")
            with self.assertRaises(trainer.InputError):
                trainer.runtime_image_label_predict({"model_dir": str(out), "pixels": gray(20)})


class ImageLabelReportTest(unittest.TestCase):
    # {"責務":{"ImageLabelReportTest":"画像分類の詳細（混同行列と指標）が正解率と整合することを確かめる"},
    #  "処理":["学習して詳細を読む","混同行列の合計と正解率を確かめる"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def test_report_is_consistent_with_accuracy(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "img.json"
            rows = [{"pixels": gray(20), "label": "dark"}, {"pixels": gray(240), "label": "light"},
                    {"pixels": gray(25), "label": "dark"}, {"pixels": gray(235), "label": "light"}]
            data.write_text(json.dumps(rows), encoding="utf-8")
            out = root / "m"
            image_label.image_label_train({"dataset": str(data), "out_dir": str(out), "steps": 200})
            rep = image_label.image_label_report({"model_dir": str(out), "dataset": str(data)})
            total = sum(sum(row.values()) for row in rep["confusion"].values())
            self.assertEqual(total, 4)
            correct = sum(rep["confusion"][t].get(t, 0) for t in rep["confusion"])
            self.assertAlmostEqual(rep["accuracy"], correct / 4)
            self.assertEqual(set(rep["labels"]), {"dark", "light"})

    def test_seed_of_wrong_type_is_an_input_error(self):
        # seed に null・配列・真偽値を渡すと InputError で拒否する（U372）
        import trainer
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "img.json"
            data.write_text(json.dumps([{"pixels": gray(20), "label": "dark"}, {"pixels": gray(230), "label": "light"}]), encoding="utf-8")
            for bad in (None, [0], True):
                with self.subTest(seed=bad), self.assertRaises(trainer.InputError):
                    image_label.image_label_train({"dataset": str(data), "out_dir": str(root / "m"), "seed": bad})


if __name__ == "__main__":
    unittest.main()
