#!/usr/bin/env python3
# 画像入力の判断（image-label）の境界値の試験（U123）: 件数の下限、1 件の拒否、ラベルが二種類ちょうどの時、画像の大きさが違う予測。
# {"責務":{"ImageLabelEdgeTest":"画像入力の判断の境界値が、件数の下限と大きさの違いを正しく扱うことを確かめる"},
#  "処理":["1 件のデータを拒否する","二件・二ラベルの最小の学習を通す","学習と違う大きさの画像も予測できることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import image_label  # noqa: E402
from test_image_label import gray  # noqa: E402


class ImageLabelEdgeTest(unittest.TestCase):
    # {"責務":{"ImageLabelEdgeTest":"画像入力の判断の境界値"},"処理":["各境界を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_single_row_is_refused(self):
        # 件数は 2 件以上。1 件では ValueError
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp, "img.json")
            data.write_text(json.dumps([{"pixels": gray(20), "label": "dark"}]), encoding="utf-8")
            with self.assertRaises(ValueError):
                image_label.image_label_train({"dataset": str(data), "out_dir": str(Path(tmp, "m"))})

    def test_two_rows_two_labels_is_the_minimum(self):
        # 二件・二ラベルの最小の学習は通る
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp, "img.json")
            data.write_text(json.dumps([{"pixels": gray(20), "label": "dark"},
                                        {"pixels": gray(240), "label": "light"}]), encoding="utf-8")
            res = image_label.image_label_train({"dataset": str(data), "out_dir": str(Path(tmp, "m")),
                                                 "steps": 50, "seed": 0})
            self.assertEqual(res["labels"], 2)

    def test_prediction_accepts_a_different_size(self):
        # 学習と違う大きさの画像も、格子に平均して予測できる（特徴の長さは一定）
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp, "img.json")
            data.write_text(json.dumps([{"pixels": gray(20), "label": "dark"},
                                        {"pixels": gray(240), "label": "light"}]), encoding="utf-8")
            out = Path(tmp, "m")
            image_label.image_label_train({"dataset": str(data), "out_dir": str(out), "steps": 50, "seed": 0})
            res = image_label.image_label_predict({"model_dir": str(out), "pixels": gray(20, 16)})
            self.assertIn(res["label"], {"dark", "light"})


if __name__ == "__main__":
    unittest.main()
