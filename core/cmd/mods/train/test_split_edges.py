#!/usr/bin/env python3
# データの分割の検査の境界値の試験: 学習と検証の重なり・検証と評価の重なり、件数の数え方、空白の行、空のファイル。
# {"責務":{"SplitEdgeTest":"分割の検査が、すべての組の重なりを止め、件数を行の数で数えることを確かめる"},
#  "処理":["train と validation の重なりを拒否する","validation と test の重なりを拒否する","件数は重複した行も数え、重なりは一つにまとめる","空白だけの行は数えず、空のファイルは拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import split_check  # noqa: E402
from test_split_check import write  # noqa: E402


class SplitEdgeTest(unittest.TestCase):
    # {"責務":{"SplitEdgeTest":"分割の検査の境界値"},"処理":["各組の重なりを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_train_validation_overlap_is_blocking(self):
        # 学習と検証の重なりも、阻害する誤りになる
        with tempfile.TemporaryDirectory() as tmp:
            tr = write(tmp, "train.txt", "a\tx\nb\ty\n")
            va = write(tmp, "val.txt", "a\tx\n")
            te = write(tmp, "test.txt", "c\tz\n")
            r = split_check.split_check({"train": tr, "validation": va, "test": te})
            self.assertFalse(r["ok"])
            self.assertEqual(r["overlaps"]["train/validation"], 1)

    def test_validation_test_overlap_is_blocking(self):
        # 検証と評価の重なりも、阻害する誤りになる
        with tempfile.TemporaryDirectory() as tmp:
            tr = write(tmp, "train.txt", "a\tx\n")
            va = write(tmp, "val.txt", "b\ty\n")
            te = write(tmp, "test.txt", "b\ty\n")
            r = split_check.split_check({"train": tr, "validation": va, "test": te})
            self.assertFalse(r["ok"])
            self.assertEqual(r["overlaps"]["validation/test"], 1)

    def test_counts_include_duplicates_but_overlap_counts_distinct(self):
        # 件数は行の数（重複を含む）、重なりは同じ行を一つとして数える
        with tempfile.TemporaryDirectory() as tmp:
            tr = write(tmp, "train.txt", "a\tx\na\tx\nb\ty\n")
            te = write(tmp, "test.txt", "a\tx\na\tx\n")
            r = split_check.split_check({"train": tr, "test": te})
            self.assertEqual(r["counts"]["train"], 3)
            self.assertEqual(r["counts"]["test"], 2)
            self.assertEqual(r["overlaps"]["train/test"], 1)

    def test_blank_lines_are_not_counted(self):
        # 空白だけの行は件数に入れない
        with tempfile.TemporaryDirectory() as tmp:
            tr = write(tmp, "train.txt", "a\tx\n   \n\nb\ty\n")
            te = write(tmp, "test.txt", "c\tz\n")
            r = split_check.split_check({"train": tr, "test": te})
            self.assertEqual(r["counts"]["train"], 2)

    def test_empty_file_is_invalid(self):
        # 空のファイルは INVALID_INPUT（ValueError）
        with tempfile.TemporaryDirectory() as tmp:
            tr = write(tmp, "train.txt", "a\tx\n")
            te = write(tmp, "test.txt", "\n  \n")
            with self.assertRaises(ValueError):
                split_check.split_check({"train": tr, "test": te})


if __name__ == "__main__":
    unittest.main()
