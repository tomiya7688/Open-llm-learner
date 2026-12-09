# 純正 Runtime の説明文生成（runtime_caption）の試験。照合を通してから、img2txt_generate と同じ説明文を返すことを確かめる。
# {"責務":{"RuntimeCaptionTest":"runtime_caption が manifest の照合を行い、改ざんと形式違いを拒否し、結果は img2txt_generate と一致することを確かめる"},
#  "処理":["小さな img2txt を学習し、manifest を書く","照合の成功と、img2txt_generate との一致を確かめる","改ざんと入力の誤りを拒否することを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに学習の成果物と manifest を書く"}}
import json
import os
import tempfile
import unittest
from pathlib import Path

import img2txt
import trainer


# {"責務":{"image":"8×8 の一様な濃淡の画像を作る"},"引数":{"v":"濃淡（0〜255）"},"戻り値":"画素の二次元の一覧"}
def image(v):
    return [[v] * 8 for _ in range(8)]


class RuntimeCaptionTest(unittest.TestCase):
    # {"責務":{"setUp":"小さな img2txt を一時フォルダに学習し、manifest を書く"},"処理":["説明文の組を学習する","manifest を書く"],"副作用":{"ファイル":"一時フォルダに成果物を書く"}}
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name)
        data = root / "data.json"
        data.write_text(json.dumps([{"pixels": image(0), "text": "dark"},
                                    {"pixels": image(255), "text": "light"}]), encoding="utf-8")
        self.model_dir = root / "model"
        img2txt.img2txt_train({"dataset": str(data), "out_dir": str(self.model_dir),
                               "d_model": 16, "steps": 4, "seed": 0})
        trainer.export_manifest({"model_dir": str(self.model_dir),
                                 "out_path": str(self.model_dir / "manifest.json")})

    # {"責務":{"tearDown":"一時フォルダを消す"},"副作用":{"ファイル":"一時フォルダを消す"}}
    def tearDown(self):
        self._tmp.cleanup()

    # {"責務":{"test_caption_matches_img2txt_generate":"照合を通した説明文は、img2txt_generate の結果と一致する"}}
    def test_caption_matches_img2txt_generate(self):
        req = {"model_dir": str(self.model_dir), "pixels": image(0), "max_new_tokens": 6}
        self.assertEqual(trainer.runtime_caption(req)["text"],
                         img2txt.img2txt_generate(req)["text"])

    # {"責務":{"test_tampered_weights_are_rejected":"重みを書き換えた成果物は、生成の前に拒否する"}}
    def test_tampered_weights_are_rejected(self):
        weights = self.model_dir / "model.pt"
        weights.write_bytes(weights.read_bytes() + b"x")
        with self.assertRaises(trainer.InputError):
            trainer.runtime_caption({"model_dir": str(self.model_dir), "pixels": image(0)})

    # {"責務":{"test_bad_pixels_are_invalid":"画素の形が不正な入力は INVALID_INPUT になる"}}
    def test_bad_pixels_are_invalid(self):
        with self.assertRaises(ValueError):
            trainer.runtime_caption({"model_dir": str(self.model_dir), "pixels": [1, 2, 3]})


if __name__ == "__main__":
    unittest.main()
