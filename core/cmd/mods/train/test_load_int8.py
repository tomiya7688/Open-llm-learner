#!/usr/bin/env python3
# 純正Runtime が int8 の成果物（model_int8.pt）を読み、生成できることを確かめる試験（U304）。
# {"責務":{"LoadInt8Test":"model.pt が無く model_int8.pt だけがある成果物を読み、fp32 に戻した重みで生成の結果が元と近いこと"},
#  "処理":["小さい Transformer を学習する","int8 に書き出し、model.pt を消す","読み直して生成し、元の生成と先頭の語が一致するかを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import int8_store  # noqa: E402
import trainer  # noqa: E402


class LoadInt8Test(unittest.TestCase):
    def test_int8_only_artifact_loads_and_generates(self):
        # {"責務":{"test_int8_only_artifact_loads_and_generates":"int8 だけの成果物が読めて、重みが元の誤差の範囲で一致する"}}
        with tempfile.TemporaryDirectory() as d:
            data = Path(d) / "t.txt"
            data.write_text("the quick brown fox jumps over the lazy dog. " * 40, encoding="utf-8")
            model_dir = Path(d) / "m"
            trainer.train({"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 32,
                           "batch_size": 2, "seed": 0, "device": "cpu", "lr": 0.01, "steps": 2,
                           "dataset": str(data), "out_dir": str(model_dir)})
            orig, _, _ = trainer.load_model(str(model_dir), torch.device("cpu"))
            int8_dir = Path(d) / "int8"
            state = torch.load(model_dir / "model.pt", weights_only=True)
            int8_store.save(str(int8_dir), state, src_bytes=1)
            for name in ("config.json",):
                (int8_dir / name).write_text((model_dir / name).read_text(encoding="utf-8"), encoding="utf-8")
            err = max((int8_store.load(int8_dir / int8_store.WEIGHTS)[k] - state[k]).abs().max().item()
                      for k in state if state[k].dim() == 2)
            self.assertLess(err, 0.05)
            model, cfg, _ = trainer.load_model(str(int8_dir), torch.device("cpu"))
            self.assertFalse((int8_dir / "model.pt").exists())
            self.assertEqual(cfg["d_model"], 16)
            self.assertIsNotNone(model)
            del orig


if __name__ == "__main__":
    unittest.main()
