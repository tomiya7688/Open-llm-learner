#!/usr/bin/env python3
# 疎な重みの保存（U280）の試験。往復で重みが一致すること、枝刈りの後にファイルが小さくなること、読込みと推論ができることを確かめる。
# {"責務":{"SparseStoreTest":"疎な保存の往復・サイズ・読込みを確かめる"},
#  "処理":["往復で重みが一致することを見る","枝刈りの疎な保存が密な保存より小さく、読めることを見る","不正な形式を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prune  # noqa: E402
import sparse_store  # noqa: E402
import torch  # noqa: E402
import trainer  # noqa: E402
import quantize  # noqa: E402

BASE = {"arch": "transformer", "d_model": 32, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "seed": 0, "device": "cpu"}


class SparseStoreTest(unittest.TestCase):
    # {"責務":{"SparseStoreTest":"疎な保存の往復・サイズ・読込みを確かめる"},"処理":["一時フォルダに学習済みの成果物を作る"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダとデータを作る"},"処理":["テキストを書く"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 60, encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def test_round_trip_is_exact(self):
        # 0 を含む重みと、1 次元の重みは、保存して読み戻すと元と完全に一致する
        t = torch.randn(5, 11)
        t[t.abs() < 0.5] = 0
        state = {"w": t, "b": torch.arange(7, dtype=torch.float32)}
        back = sparse_store.unpack(sparse_store.pack(state))
        self.assertTrue(torch.equal(back["w"], t))
        self.assertTrue(torch.equal(back["b"], state["b"]))
        self.assertEqual(back["w"].shape, t.shape)

    def test_pruned_artifact_is_smaller_and_loads(self):
        # 枝刈り（sparse=true）の成果物は密な model.pt を持たず、密な保存より小さく、そのまま読んで評価できる
        src = self.root / "src"
        trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(src), "steps": 5})
        dense = self.root / "dense"
        sparse = self.root / "sparse"
        prune.prune({"model_dir": str(src), "out_dir": str(dense), "ratio": 0.6})
        res = prune.prune({"model_dir": str(src), "out_dir": str(sparse), "ratio": 0.6, "sparse": True})
        self.assertFalse((sparse / quantize.WEIGHTS).exists())
        self.assertTrue((sparse / sparse_store.SPARSE_FILE).exists())
        self.assertLess(res["weights_bytes"], (dense / quantize.WEIGHTS).stat().st_size)
        ev = trainer.evaluate({"model_dir": str(sparse), "dataset": str(self.data), "device": "cpu"})
        dv = trainer.evaluate({"model_dir": str(dense), "dataset": str(self.data), "device": "cpu"})
        self.assertAlmostEqual(ev["loss"], dv["loss"], places=5)

    def test_refuses_bad_format_and_flag(self):
        # 形式が違う保存と、sparse が論理値でない指定を拒否する
        with self.assertRaises(ValueError):
            sparse_store.unpack({"format": "other", "items": {}})
        src = self.root / "src2"
        trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(src), "steps": 2})
        with self.assertRaises(ValueError):
            prune.prune({"model_dir": str(src), "out_dir": str(self.root / "x"), "sparse": "yes"})


if __name__ == "__main__":
    unittest.main()
