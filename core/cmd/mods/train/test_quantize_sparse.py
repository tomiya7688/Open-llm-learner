#!/usr/bin/env python3
# 疎な保存の成果物の量子化（U290）の試験。sparse.pt から fp16 の密な成果物を作り、読めて評価できることを確かめる。
# {"責務":{"QuantizeSparseTest":"疎な保存の枝刈りを量子化し、密な model.pt を持つ成果物として読めることを確かめる"},
#  "処理":["学習して疎な保存で枝刈りする","fp16 に量子化する","量子化の出力に model.pt があり、sparse.pt が無く、評価できることを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prune  # noqa: E402
import quantize  # noqa: E402
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "seed": 0, "device": "cpu"}


class QuantizeSparseTest(unittest.TestCase):
    # {"責務":{"QuantizeSparseTest":"疎な保存の量子化を確かめる"},"処理":["一時フォルダを用意する"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダとデータを作る"},"処理":["テキストを書く"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 60, encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def test_sparse_artifact_quantizes_to_dense(self):
        # 疎な枝刈りの成果物を fp16 にし、密な model.pt を持つ成果物として評価できる
        src = self.root / "src"
        trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(src), "steps": 4})
        pruned = self.root / "pruned"
        prune.prune({"model_dir": str(src), "out_dir": str(pruned), "ratio": 0.5, "sparse": True})
        quant = self.root / "quant"
        res = quantize.quantize({"model_dir": str(pruned), "out_dir": str(quant), "level": "fp16"})
        self.assertEqual(res["level"], "fp16")
        self.assertTrue((quant / quantize.WEIGHTS).exists())
        self.assertFalse((quant / "sparse.pt").exists())
        ev = trainer.evaluate({"model_dir": str(quant), "dataset": str(self.data), "device": "cpu"})
        self.assertTrue(ev["loss"] == ev["loss"])  # 有限（NaN でない）


if __name__ == "__main__":
    unittest.main()
