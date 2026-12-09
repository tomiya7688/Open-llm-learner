#!/usr/bin/env python3
# 純正 Runtime の生成が、学習MODの生成と複数の arch（transformer・lstm・gru）で一致することを確かめる試験（U119）。
# {"責務":{"RuntimeArchesTest":"arch ごとに、純正 Runtime の生成が学習MODの生成と一致し、照合を通ることを確かめる"},
#  "処理":["arch ごとに小さな成果物を学習し、manifest を書く","runtime_generate と generate の continuation を比べる","runtime_evaluate と evaluate の perplexity を比べる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに学習の成果物を書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

ARCHES = ["transformer", "lstm", "gru"]


class RuntimeArchesTest(unittest.TestCase):
    # {"責務":{"RuntimeArchesTest":"arch ごとの純正 Runtime の一致"},"処理":["各 arch で一致を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_runtime_matches_trainer_for_each_arch(self):
        # 各 arch で、純正 Runtime の生成と評価は学習MODの結果と一致する
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus.txt"
            corpus.write_text("the quick brown fox jumps over the lazy dog. " * 40, encoding="utf-8")
            for arch in ARCHES:
                with self.subTest(arch=arch):
                    model_dir = root / arch
                    trainer.train({"dataset": str(corpus), "out_dir": str(model_dir), "arch": arch,
                                   "d_model": 16, "n_layer": 1, "context": 16, "batch_size": 4,
                                   "steps": 2, "device": "cpu"})
                    trainer.export_manifest({"model_dir": str(model_dir),
                                             "out_path": str(model_dir / "manifest.json")})
                    req = {"model_dir": str(model_dir), "prompt": "the ", "max_new_tokens": 8,
                           "temperature": 0.0, "seed": 1, "device": "cpu"}
                    self.assertEqual(trainer.runtime_generate(req)["continuation"],
                                     trainer.generate(req)["continuation"])
                    ev = {"model_dir": str(model_dir), "dataset": str(corpus), "device": "cpu"}
                    self.assertAlmostEqual(trainer.runtime_evaluate(ev)["perplexity"],
                                           trainer.evaluate(ev)["perplexity"], places=6)


if __name__ == "__main__":
    unittest.main()
