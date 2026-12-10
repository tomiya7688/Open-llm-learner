#!/usr/bin/env python3
# torch.compile の確認（U271）の試験。コンパイルした順伝播が通常の実行と一致すること、不正な長さを拒否することを確かめる。
# {"責務":{"CompileCheckTest":"compile の結果が通常の実行と一致し、不正な入力を拒否することを確かめる"},
#  "処理":["小さな成果物を学習する","compile_check で一致を見る","長さの範囲外を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import speedup  # noqa: E402
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "seed": 0, "device": "cpu"}


class CompileCheckTest(unittest.TestCase):
    # {"責務":{"CompileCheckTest":"compile の確認を確かめる"},"処理":["一時フォルダを用意する"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダと成果物を作る"},"処理":["テキストを書いて学習する"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 60, encoding="utf-8")
        self.model = self.root / "m"
        trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(self.model), "steps": 2})

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def test_compiled_matches_eager(self):
        # コンパイルできる環境では、結果が通常の実行と一致する（できない環境では理由つきで返る）
        res = speedup.compile_check({"model_dir": str(self.model), "length": 8})
        if res["compiled"]:
            self.assertTrue(res["same"])
        else:
            self.assertIn("reason", res)

    def test_refuses_out_of_range_length(self):
        # 文脈の長さを超える長さは拒否する
        with self.assertRaises(trainer.InputError):
            speedup.compile_check({"model_dir": str(self.model), "length": 99})


if __name__ == "__main__":
    unittest.main()
