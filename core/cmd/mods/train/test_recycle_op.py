#!/usr/bin/env python3
# recycle_cycle の op 表への登録（U907）の試験。正常な呼出し、不正な引数の拒否、操作の一覧に載ることを確かめる。
# {"責務":{"RecycleCycleOpTest":"trainer の OPS に recycle_cycle が登録され、入口から一回まわり、不正な入力を InputError で拒否することを確かめる"},
#  "処理":["OPS と main.go に登録されていることを見る","小さな成果物で OPS 経由に 1 周期回す","空の要求・不正な値を InputError で拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quantize  # noqa: E402
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 32, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "steps": 3}


class RecycleCycleOpTest(unittest.TestCase):
    # {"責務":{"RecycleCycleOpTest":"op 表の recycle_cycle を確かめる"},"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"旧データ・新データと正本の成果物を作る"},"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.old = self.root / "old.txt"
        self.old.write_text("the cat sat on the mat. " * 40, encoding="utf-8")
        self.new = self.root / "new.txt"
        self.new.write_text("a dog ran in the park. " * 40, encoding="utf-8")
        self.src = self.root / "src"
        trainer.train({**BASE, "dataset": str(self.old), "out_dir": str(self.src)})

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def test_registered(self):
        # OPS に recycle_cycle があり、既存の prune_rounds も残る
        self.assertIn("recycle_cycle", trainer.OPS)
        self.assertIs(trainer.OPS["recycle_cycle"], trainer.recycle_cycle_op)
        self.assertIn("prune_rounds", trainer.OPS)

    def test_listed_in_go_table(self):
        # 操作の一覧（main.go の handler 表）に載っている
        src = (Path(__file__).resolve().parent / "main.go").read_text(encoding="utf-8")
        self.assertIsNotNone(re.search(r'handler\("recycle_cycle"\)', src))

    def test_run_through_ops(self):
        # OPS 経由で 1 周期回り、判定と損失の記録が返り、accept なら派生が残る
        out = self.root / "out"
        res = trainer.OPS["recycle_cycle"]({"op": "recycle_cycle", "model_dir": str(self.src),
                                            "out_dir": str(out), "dataset": str(self.old),
                                            "new_dataset": str(self.new), "ratio": 0.5, "focus_steps": 2,
                                            "consolidate_steps": 2, "max_regression": 100.0,
                                            "min_gain": -100.0})
        self.assertEqual(res["verdict"], "accept")
        for key in ("reason", "reinit_channels", "old_before", "old_after", "new_before", "new_after"):
            self.assertIn(key, res)
        self.assertTrue((out / quantize.WEIGHTS).exists())

    def test_empty_request_rejected(self):
        # 空の要求は成功せずに InputError で止まる
        with self.assertRaises(trainer.InputError):
            trainer.OPS["recycle_cycle"]({})

    def test_non_dict_request_rejected(self):
        # 辞書でない要求は InputError で拒否する
        with self.assertRaises(trainer.InputError):
            trainer.OPS["recycle_cycle"]("not a dict")

    def test_bad_arguments_rejected(self):
        # 不正な focus_steps・consolidate_steps・budget は InputError で拒否し、派生を作らない
        base = {"model_dir": str(self.src), "dataset": str(self.old), "new_dataset": str(self.new)}
        cases = [{"focus_steps": -1}, {"focus_steps": True}, {"consolidate_steps": 1.5},
                 {"seed": "x"}, {"dataset": ""}]
        for i, extra in enumerate(cases):
            out = self.root / f"bad{i}"
            with self.subTest(extra=extra):
                with self.assertRaises(trainer.InputError):
                    trainer.OPS["recycle_cycle"]({**base, "out_dir": str(out), **extra})
                self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
