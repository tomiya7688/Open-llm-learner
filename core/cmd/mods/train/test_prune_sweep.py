#!/usr/bin/env python3
# 枝刈りの割合ごとの計測（tools/cloud/prune_sweep.py、U294）の試験。割合が増えると疎な保存が小さくなり、表と JSON が出ることを確かめる。
# {"責務":{"PruneSweepTest":"割合ごとの大きさと損失の計測、表と JSON の出力、不正な割合の拒否を確かめる"},
#  "処理":["小さな成果物を学習する","2 割合で計測し、疎な保存の大きさが割合とともに減ることを見る","表と JSON が出ることを見る","不正な割合の列を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SPEC = importlib.util.spec_from_file_location("prune_sweep", ROOT / "tools" / "cloud" / "prune_sweep.py")
prune_sweep = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(prune_sweep)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 32, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "seed": 0, "device": "cpu"}


class PruneSweepTest(unittest.TestCase):
    # {"責務":{"PruneSweepTest":"計測の挙動を確かめる"},"処理":["一時フォルダを用意する"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダと成果物を作る"},"処理":["テキストを書いて学習する"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 60, encoding="utf-8")
        self.model = self.root / "m"
        trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(self.model), "steps": 3})

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def test_sparse_shrinks_with_ratio_and_table_is_printed(self):
        # 割合が大きいほど疎な保存が小さくなり、表と JSON が出る
        out = self.root / "sweep"
        out_buf = io.StringIO()
        with redirect_stdout(out_buf):
            code = prune_sweep.main(["prune_sweep.py", str(self.model), str(self.data), str(out),
                                     "--ratios", "0.1,0.6"])
        self.assertEqual(code, 0)
        rows = json.loads((out / "sweep.json").read_text(encoding="utf-8"))
        self.assertLess(rows[1]["sparse_bytes"], rows[0]["sparse_bytes"])
        self.assertIn("割合", out_buf.getvalue())

    def test_refuses_bad_ratio_lists(self):
        # 空の列や数の超過は拒否する
        with self.assertRaises(ValueError):
            prune_sweep.sweep(str(self.model), str(self.data), str(self.root / "x"), [])


if __name__ == "__main__":
    unittest.main()
