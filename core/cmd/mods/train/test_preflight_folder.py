#!/usr/bin/env python3
# Dataset の事前検査のフォルダ対応の試験（U351）。フォルダを datasets.preflight_folder で検査し、使えるファイルのあるフォルダは通り、空や無いパスは拒否され、ファイルの挙動は変わらないことを確かめる。
# {"責務":{"PreflightFolderTest":"事前検査のフォルダの分岐と、ファイルの既存の挙動が正しいことを確かめる"},
#  "処理":["使えるファイルのあるフォルダが通ることを確かめる","空のフォルダと使えるファイルの無いフォルダを拒否する","存在しないパスを拒否する","ファイルのパスの既存の挙動（正しい形・形式の誤り）が変わらないことを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import preflight  # noqa: E402

CLEAN = "pos\tよい\npos\t楽しい\nneg\tつまらない\nneg\t悪い\n"


def write(path, text):
    # {"責務":{"write":"パスにテキストを書く"},"引数":{"path":"書くパス","text":"内容"},"戻り値":"なし","副作用":{"ファイル":"書く（親フォルダは作る）"}}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


class PreflightFolderTest(unittest.TestCase):
    # {"責務":{"PreflightFolderTest":"事前検査のフォルダの分岐の試験"},"処理":["各試験で一時フォルダを作る"],"引数":[],"戻り値":[],"副作用":{}}

    def test_folder_with_usable_files_passes(self):
        # 使えるファイル（.txt）のあるフォルダは通り、中身の行数と判定が返る
        with tempfile.TemporaryDirectory() as tmp:
            d = os.path.join(tmp, "data")
            write(os.path.join(d, "a.txt"), CLEAN)
            write(os.path.join(d, "sub", "b.txt"), "pos\tよい\n")
            r = preflight.preflight({"dataset": d})
            self.assertTrue(r["ok"], r["errors"])
            self.assertEqual(r["rows"], 5)
            self.assertEqual(r["labels"], {"neg": 2, "pos": 3})

    def test_empty_folder_is_rejected(self):
        # 空のフォルダは、使えるファイル無しの理由を含めて拒否される
        with tempfile.TemporaryDirectory() as tmp:
            d = os.path.join(tmp, "empty")
            os.makedirs(d)
            with self.assertRaises(ValueError) as cm:
                preflight.preflight({"dataset": d})
            self.assertIn("学習に使えるファイル", str(cm.exception))

    def test_folder_without_usable_files_is_rejected(self):
        # 使えない拡張子だけのフォルダは拒否される
        with tempfile.TemporaryDirectory() as tmp:
            d = os.path.join(tmp, "bin")
            write(os.path.join(d, "x.bin"), "abc")
            with self.assertRaises(ValueError):
                preflight.preflight({"dataset": d})

    def test_missing_path_is_rejected(self):
        # 存在しないパスは拒否される
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                preflight.preflight({"dataset": os.path.join(tmp, "nothing")})

    def test_file_path_behavior_unchanged(self):
        # ファイルのパスは従来どおり検査され、形式の誤りは阻害する誤りとして数えられる
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "d.txt")
            write(p, "pos\tよい\nラベルなしの行\n")
            r = preflight.preflight({"dataset": p})
            self.assertFalse(r["ok"])
            self.assertEqual(r["rows"], 2)
            self.assertEqual(len(r["errors"]), 1)
            self.assertIn("2 行目", r["errors"][0])


if __name__ == "__main__":
    unittest.main()
