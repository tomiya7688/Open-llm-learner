#!/usr/bin/env python3
# データの分割の検査の試験: 分割の件数、学習と評価の重なりの拒否、validation を省いた場合、不正な要求の拒否。
# {"責務":{"SplitCheckTest":"分割の検査が、学習と評価の重なりを止め、件数を正しく報告することを確かめる"},
#  "処理":["重なりの無い分割が ok になることを確かめる","test と train の重なりを拒否する","validation を省いた場合を確かめる","不正な要求を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import split_check  # noqa: E402


def write(tmp, name, text):
    # {"責務":{"write":"一時フォルダにテキストを書き、パスを返す"},"引数":{"tmp":"フォルダ","name":"ファイル名","text":"内容"},"戻り値":"パス","副作用":{"ファイル":"書く"}}
    path = os.path.join(tmp, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


class SplitCheckTest(unittest.TestCase):
    # {"責務":{"SplitCheckTest":"データの分割の検査"},"処理":["各検査の振る舞いを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_disjoint_splits_are_ok(self):
        # {"責務":{"test_disjoint_splits_are_ok":"重なりの無い分割が ok で、件数が数えられることを確かめる"},"処理":["三つの分割を作って検査する"],"引数":[],"戻り値":[],"副作用":{}}
        with tempfile.TemporaryDirectory() as tmp:
            rep = split_check.split_check({
                "train": write(tmp, "tr", "a\tx\nb\ty\n"),
                "validation": write(tmp, "va", "c\tz\n"),
                "test": write(tmp, "te", "d\tw\n"),
            })
        self.assertTrue(rep["ok"])
        self.assertEqual(rep["counts"], {"train": 2, "validation": 1, "test": 1})
        self.assertEqual(rep["overlaps"]["train/test"], 0)

    def test_test_overlapping_train_is_blocking(self):
        # {"責務":{"test_test_overlapping_train_is_blocking":"test と train の同じ行を阻害する誤りにすることを確かめる"},"処理":["同じ行を train と test に入れる"],"引数":[],"戻り値":[],"副作用":{}}
        with tempfile.TemporaryDirectory() as tmp:
            rep = split_check.split_check({
                "train": write(tmp, "tr", "a\tx\nb\ty\n"),
                "test": write(tmp, "te", "a\tx\n"),
            })
        self.assertFalse(rep["ok"])
        self.assertEqual(rep["overlaps"]["train/test"], 1)
        self.assertTrue(any("train と test" in e for e in rep["errors"]))

    def test_validation_can_be_omitted(self):
        # {"責務":{"test_validation_can_be_omitted":"validation を省いても train と test だけで検査できることを確かめる"},"処理":["validation を省く"],"引数":[],"戻り値":[],"副作用":{}}
        with tempfile.TemporaryDirectory() as tmp:
            rep = split_check.split_check({"train": write(tmp, "tr", "a\tx\n"), "test": write(tmp, "te", "b\ty\n")})
        self.assertTrue(rep["ok"])
        self.assertNotIn("validation", rep["counts"])

    def test_invalid_requests_are_rejected(self):
        # {"責務":{"test_invalid_requests_are_rejected":"test が無い要求と、読めないパスを拒否することを確かめる"},"処理":["test を省く","存在しないパスを渡す"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            split_check.split_check({"train": "x"})
        with self.assertRaises(ValueError):
            split_check.split_check({"train": "/nonexistent-xyz/a", "test": "/nonexistent-xyz/b"})


if __name__ == "__main__":
    unittest.main()
