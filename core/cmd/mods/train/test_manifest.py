#!/usr/bin/env python3
# manifest.json（形式 open-llm-learner.manifest 版 1）の書き出しを確かめる試験。
# {"責務":{"ManifestTest":"成果物の一覧が、ファイルの sha256・テンソルの形・構造の記録と一致することを確かめる"},
#  "処理":["小さな成果物（config.json・model.pt）を作る","export_manifest を呼び、一覧を読んで元と比べる","成果物が無い時と書き出し先が無い時の拒否を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402


class ManifestTest(unittest.TestCase):
    # {"責務":{"ManifestTest":"manifest.json の内容と拒否の動きを確かめる"},
    #  "処理":["成果物を作り、一覧を書く","一覧の形式名・版・構造・sha256・テンソルを元と比べる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def make_artifact(self, root):
        # 構造（gru）の config.json と、重みの model.pt を置く
        model_dir = Path(root) / "model"
        model_dir.mkdir()
        cfg = {"arch": "gru", "vocab_size": 256, "d_model": 8, "layers": 1}
        (model_dir / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
        state = {"emb.weight": torch.arange(16, dtype=torch.float32).reshape(2, 8)}
        torch.save(state, model_dir / "model.pt")
        return model_dir

    def test_manifest_matches_files_and_tensors(self):
        # 形式名・版・構造、ファイルの sha256・大きさ、テンソルの形と型が元と一致する
        with tempfile.TemporaryDirectory() as root:
            model_dir = self.make_artifact(root)
            out = Path(root) / "manifest.json"
            res = trainer.export_manifest({"model_dir": str(model_dir), "out_path": str(out)})
            self.assertEqual(res["tensors"], 1)
            doc = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(doc["format"], "open-llm-learner.manifest")
            self.assertEqual(doc["format_version"], "1")
            self.assertEqual(doc["arch"], "gru")
            self.assertEqual(doc["tensors"]["emb.weight"], {"shape": [2, 8], "dtype": "float32"})
            digest = hashlib.sha256((model_dir / "model.pt").read_bytes()).hexdigest()
            self.assertEqual(doc["files"]["model.pt"]["sha256"], digest)
            self.assertNotIn("manifest.json", doc["files"])

    def test_missing_artifact_is_rejected(self):
        # config.json と model.pt の無い成果物は入力の誤り
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(trainer.InputError):
                trainer.export_manifest({"model_dir": root, "out_path": str(Path(root) / "m.json")})

    def test_missing_output_folder_is_rejected(self):
        # 書き出し先のフォルダが無いと入力の誤り
        with tempfile.TemporaryDirectory() as root:
            model_dir = self.make_artifact(root)
            with self.assertRaises(trainer.InputError):
                trainer.export_manifest({"model_dir": str(model_dir), "out_path": str(Path(root) / "no" / "m.json")})


if __name__ == "__main__":
    unittest.main()
