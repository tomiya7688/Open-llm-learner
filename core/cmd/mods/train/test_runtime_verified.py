#!/usr/bin/env python3
# 照合を通す判断・説明文の Runtime（runtime_judgment_predict・runtime_caption）の試験: 正しい成果物は動き、改ざんは拒否される。
# {"責務":{"RuntimeVerifiedTest":"判断と説明文の成果物が、読込み前の manifest 照合を通ってから動くことを確かめる"},
#  "処理":["判断の成果物と説明文の成果物を作り manifest を書く","正しい成果物で予測と生成が動くことを確かめる","改ざんした成果物を拒否することを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに成果物を書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402
import judgment  # noqa: E402
import img2txt  # noqa: E402


def image(v):
    return [[v] * 8 for _ in range(8)]


class RuntimeVerifiedTest(unittest.TestCase):
    # {"責務":{"RuntimeVerifiedTest":"照合を通す予測と生成の正しさと拒否を確かめる"},
    #  "処理":["二つの成果物を作る","正しい場合の結果を確かめる","改ざん後の拒否を確かめる"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        data = root / "judge.tsv"
        data.write_text("good\tgreat product\nbad\tawful thing\ngood\tnice and fine\nbad\tbroken junk\n", encoding="utf-8")
        self.judge = root / "judge"
        judgment.judgment_train({"dataset": str(data), "out_dir": str(self.judge), "dim": 64, "ngram_max": 2, "epochs": 3, "seed": 0})
        trainer.export_manifest({"model_dir": str(self.judge), "out_path": str(self.judge / "manifest.json")})
        cap = root / "caption.json"
        cap.write_text(json.dumps([{"pixels": image(10), "text": "dark"}, {"pixels": image(240), "text": "light"}]), encoding="utf-8")
        self.cap = root / "cap"
        img2txt.img2txt_train({"dataset": str(cap), "out_dir": str(self.cap), "steps": 2, "d_model": 8, "seed": 0})
        trainer.export_manifest({"model_dir": str(self.cap), "out_path": str(self.cap / "manifest.json")})

    def tearDown(self):
        self.tmp.cleanup()

    def test_verified_judgment_and_caption_run(self):
        # 正しい成果物では予測と生成が動く
        pred = trainer.runtime_judgment_predict({"model_dir": str(self.judge), "text": "great"})
        self.assertIn(pred["label"], ("good", "bad"))
        cap = trainer.runtime_caption({"model_dir": str(self.cap), "pixels": image(10), "max_new_tokens": 2})
        self.assertIn("text", cap)

    def test_tampered_judgment_weights_are_refused(self):
        # 重みのファイルを書き換えると照合で拒否
        weights = self.judge / "linear.json"
        weights.write_text(weights.read_text(encoding="utf-8") + " ", encoding="utf-8")
        with self.assertRaises(trainer.InputError):
            trainer.runtime_judgment_predict({"model_dir": str(self.judge), "text": "great"})

    def test_tampered_caption_weights_are_refused(self):
        # 説明文の重みの改ざんも拒否
        with open(self.cap / "model.pt", "ab") as f:
            f.write(b"x")
        with self.assertRaises(trainer.InputError):
            trainer.runtime_caption({"model_dir": str(self.cap), "pixels": image(10), "max_new_tokens": 1})


if __name__ == "__main__":
    unittest.main()
