#!/usr/bin/env python3
# 純正Runtime 向けの学習の制約（runtime_profile: native）を確かめる試験（U269）。
# {"責務":{"RuntimeProfileTest":"native の上限（層・次元・文脈・構造）を超える設定を拒否し、範囲内の設定と既定（generic）は通すこと"},
#  "処理":["範囲外の設定を一つずつ拒否されることを見る","範囲内の native の設定で学習が完了することを見る","既定の generic は制約を受けないことを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 256,
        "batch_size": 2, "seed": 0, "device": "cpu", "lr": 0.01, "steps": 2, "runtime_profile": "native"}


class RuntimeProfileTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダと学習用のテキストを作る"},"処理":["テキストを書く"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "train.txt"
        self.data.write_text("the quick brown fox jumps over the lazy dog. " * 60, encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def _train(self, **extra):
        # {"責務":{"_train":"BASE に追加の設定を重ねて学習を走らせる"},"引数":{"extra":"追加の設定"},"戻り値":{"result":"学習の結果"}}
        return trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(self.root / "o"), **extra})

    def test_out_of_range_native_settings_are_refused(self):
        # {"責務":{"test_out_of_range_native_settings_are_refused":"層・次元・文脈・構造が上限を超える native の設定を拒否する"}}
        for extra in ({"n_layer": 5}, {"d_model": 1024, "n_head": 2}, {"context": 128},
                      {"arch": "lstm"}, {"runtime_profile": "fast"}):
            with self.subTest(extra=extra), self.assertRaises(trainer.InputError):
                self._train(**extra)

    def test_in_range_native_training_completes(self):
        # {"責務":{"test_in_range_native_training_completes":"範囲内の native の設定は学習が完了する"}}
        res = self._train()
        self.assertEqual(res["steps"], 2)

    def test_generic_is_not_limited(self):
        # {"責務":{"test_generic_is_not_limited":"既定の generic は、上限を超える層数でも制約を受けない（検査を通る）"}}
        trainer.train({**BASE, "runtime_profile": "generic", "n_layer": 5, "context": 128,
                       "dataset": str(self.data), "out_dir": str(self.root / "g"), "steps": 1})


if __name__ == "__main__":
    unittest.main()
