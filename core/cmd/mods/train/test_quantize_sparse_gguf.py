#!/usr/bin/env python3
# 疎な保存（sparse.pt）の成果物を GGUF の量子化（q8_0・q4_0 など）へ渡す対応（U925）の試験。
# {"責務":{"QuantizeSparseGgufTest":"疎な成果物の GGUF 書き出しが、密な成果物と同じバイト列になること、壊れた・欠けた入力を拒否することを確かめる"},
#  "処理":["小さな llama の成果物を学習し、同じ重み（枝刈り後）を密な model.pt と疎な sparse.pt の二つの成果物にする","dtype ごとに両方を GGUF に書き、バイト列を比べる","壊れた sparse.pt と、重みの無い成果物を拒否することを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sparse_store  # noqa: E402
import trainer  # noqa: E402

D, HEADS, LAYERS = 32, 2, 2  # q4_0 は最後の次元が 32 の倍数であることが要るため、幅は 32 にする


class QuantizeSparseGgufTest(unittest.TestCase):
    # {"責務":{"QuantizeSparseGgufTest":"疎な成果物の GGUF 書き出しを、密な成果物と照らして確かめる"},
    #  "処理":["一時フォルダに学習済みの成果物を作る"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダに小さな llama の成果物を学習で作る"},"処理":["テキストを書き、学習する"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        data = self.root / "c.txt"
        words = ["alpha", "beta", "gamma", "delta", "omega", "sigma"]
        data.write_text("".join(" ".join(words[(i * 7 + j) % len(words)] for j in range(6)) + ".\n" for i in range(40)),
                        encoding="utf-8")
        self.base = self.root / "base"
        trainer.train({"dataset": str(data), "out_dir": str(self.base), "arch": "llama", "d_model": D,
                       "n_head": HEADS, "n_layer": LAYERS, "context": 16, "batch_size": 4, "steps": 2,
                       "device": "cpu", "vocab_merges": 8})

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def _pruned(self):
        # {"責務":{"_pruned":"学習済みの重みの半分ほどを 0 にした辞書を作る（密な保存と疎な保存で同じ重みを使うため）"},
        #  "戻り値":{"state":"名前からテンソルへの辞書"}}
        state = torch.load(self.base / "model.pt", map_location="cpu", weights_only=True)
        out = {}
        for name, t in state.items():
            if t.is_floating_point() and t.dim() >= 2:
                # torch.where で 0 を入れる（t * 印 だと負の要素が -0.0 になり、疎な保存の +0.0 とバイトが違うため）
                out[name] = torch.where(t.abs() > t.abs().median(), t, torch.zeros_like(t))
            else:
                out[name] = t
        return out

    def _artifacts(self):
        # {"責務":{"_artifacts":"同じ重みの、密な成果物と疎な成果物を作る"},"処理":["設定と語彙を複製する","密な成果物は model.pt、疎な成果物は sparse.pt だけを持たせる"],
        #  "戻り値":{"dense":"密な成果物のフォルダ","sparse":"疎な成果物のフォルダ"}}
        state = self._pruned()
        dense, sparse = self.root / "dense", self.root / "sparse"
        for dst in (dense, sparse):
            shutil.copytree(self.base, dst)
            (dst / "model.pt").unlink()
        torch.save(state, dense / "model.pt")
        sparse_store.save(state, str(sparse / sparse_store.SPARSE_FILE))
        return {"dense": str(dense), "sparse": str(sparse)}

    def test_sparse_gguf_matches_dense_for_each_dtype(self):
        # {"責務":{"test_sparse_gguf_matches_dense_for_each_dtype":"f32・q8_0・q4_0 のどれでも、疎な成果物の GGUF が密な成果物と同じバイト列になる"}}
        paths = self._artifacts()
        for dtype in ("f32", "q8_0", "q4_0"):
            with self.subTest(dtype=dtype):
                d_out = self.root / f"dense_{dtype}.gguf"
                s_out = self.root / f"sparse_{dtype}.gguf"
                trainer.export_gguf({"model_dir": paths["dense"], "out_path": str(d_out), "dtype": dtype})
                res = trainer.export_gguf({"model_dir": paths["sparse"], "out_path": str(s_out), "dtype": dtype})
                self.assertEqual(res["out_path"], str(s_out))
                self.assertEqual(d_out.read_bytes(), s_out.read_bytes())

    def test_sparse_artifact_without_model_pt_is_read(self):
        # {"責務":{"test_sparse_artifact_without_model_pt_is_read":"model.pt が無く sparse.pt だけの成果物から、q8_0 の GGUF が書ける"}}
        paths = self._artifacts()
        self.assertFalse((Path(paths["sparse"]) / "model.pt").exists())
        out = self.root / "only_sparse.gguf"
        trainer.export_gguf({"model_dir": paths["sparse"], "out_path": str(out), "dtype": "q8_0"})
        self.assertGreater(out.stat().st_size, 0)

    def test_corrupt_sparse_is_rejected(self):
        # {"責務":{"test_corrupt_sparse_is_rejected":"形式の違う sparse.pt と、壊れたバイト列の sparse.pt は ValueError で拒否し、GGUF を作らない"}}
        bad_dir = self.root / "bad"
        shutil.copytree(self.base, bad_dir)
        (bad_dir / "model.pt").unlink()
        torch.save({"format": "bogus", "items": {}}, bad_dir / sparse_store.SPARSE_FILE)
        out = self.root / "bad.gguf"
        with self.assertRaises(ValueError):
            trainer.export_gguf({"model_dir": str(bad_dir), "out_path": str(out), "dtype": "q8_0"})
        self.assertFalse(out.exists())
        (bad_dir / sparse_store.SPARSE_FILE).write_bytes(b"not a torch file")
        with self.assertRaises(ValueError):
            trainer.export_gguf({"model_dir": str(bad_dir), "out_path": str(out), "dtype": "q4_0"})
        self.assertFalse(out.exists())

    def test_missing_weights_is_rejected(self):
        # {"責務":{"test_missing_weights_is_rejected":"model.pt も sparse.pt も無い成果物は ValueError で拒否する"}}
        none_dir = self.root / "none"
        shutil.copytree(self.base, none_dir)
        (none_dir / "model.pt").unlink()
        with self.assertRaises(ValueError):
            trainer.export_gguf({"model_dir": str(none_dir), "out_path": str(self.root / "n.gguf"), "dtype": "q8_0"})


if __name__ == "__main__":
    unittest.main()
