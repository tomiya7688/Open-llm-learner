#!/usr/bin/env python3
# フォルダ取込みの試験（U341）。.md とコード（.py・.go）を含むフォルダを読めること、対象外の拡張子（.png など）は読まれないこと、
# 空・存在しないフォルダを事前検査（preflight_folder）で拒否することを確かめる。
# {"責務":{"FolderKindsTest":"フォルダの種類（.md・コード・対象外）の読込みと、事前検査の拒否を確かめる"},
#  "処理":["一時フォルダに .md・.py・.go・.png などを置く","読込みが対象の拡張子だけを相対パスの順に連結することを確かめる","対象外の拡張子の内容が含まれないことを確かめる","空・存在しない・フォルダでない指定を事前検査で拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasets  # noqa: E402


class FolderKindsTest(unittest.TestCase):
    # {"責務":{"FolderKindsTest":"フォルダの種類の試験"},"処理":["各試験で一時フォルダを作る"],"引数":[],"戻り値":[],"副作用":{}}

    def _read(self, path):
        # {"責務":{"_read":"open_dataset で開いた入力の全文を返す（with で読み、閉じる）"},"引数":{"path":"データのパス"},"戻り値":{"text":"連結された本文"}}
        with datasets.open_dataset(path) as f:
            return f.read()

    def test_markdown_and_code_files_are_read_in_sorted_order(self):
        # .md・.py・.go を相対パスの昇順に、区切りの改行を挟んで連結する
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "a.md").write_text("# A\n", encoding="utf-8")
            Path(tmp, "b.py").write_text("print(1)\n", encoding="utf-8")
            (Path(tmp) / "pkg").mkdir()
            Path(tmp, "pkg", "c.go").write_text("package main\n", encoding="utf-8")
            self.assertEqual(self._read(tmp), "# A\n\nprint(1)\n\npackage main\n")

    def test_code_files_keep_indentation_and_drop_trailing_spaces(self):
        # コードは字下げを残し、行末の空白だけを取る（学習データとして揃える規則）
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "m.py").write_text("def f():  \n    return 1   \n", encoding="utf-8")
            self.assertEqual(self._read(tmp), "def f():\n    return 1\n")

    def test_unsupported_extensions_are_not_read(self):
        # .png・.csv・.json などの対象外の拡張子は、中身があっても読まれない
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "a.txt").write_text("TXTBODY\n", encoding="utf-8")
            Path(tmp, "img.png").write_bytes(b"\x89PNG\r\n\x1a\nPNGBODY")
            Path(tmp, "data.csv").write_text("CSVBODY\n", encoding="utf-8")
            Path(tmp, "conf.json").write_text("JSONBODY\n", encoding="utf-8")
            text = self._read(tmp)
            self.assertEqual(text, "TXTBODY\n")
            self.assertNotIn("PNGBODY", text)
            self.assertNotIn("CSVBODY", text)
            self.assertNotIn("JSONBODY", text)

    def test_folder_with_only_unsupported_files_is_refused(self):
        # 対象外の拡張子だけのフォルダは、open_dataset も事前検査も ValueError で拒否する
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "img.png").write_bytes(b"\x89PNG")
            with self.assertRaises(ValueError):
                self._read(tmp)
            with self.assertRaises(ValueError):
                datasets.preflight_folder(tmp)

    def test_preflight_counts_usable_files(self):
        # 事前検査は、.md・コードも含めて学習に使えるファイルの数を返す（対象外は数えない）
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "a.md").write_text("# A\n", encoding="utf-8")
            Path(tmp, "b.go").write_text("package main\n", encoding="utf-8")
            Path(tmp, "c.png").write_bytes(b"\x89PNG")
            self.assertEqual(datasets.preflight_folder(tmp), 2)

    def test_preflight_refuses_empty_folder(self):
        # 中身の無いフォルダは、学習に使えるファイルが無いとして拒否する
        with tempfile.TemporaryDirectory() as tmp:
            empty = os.path.join(tmp, "empty")
            os.makedirs(empty)
            with self.assertRaises(ValueError) as cm:
                datasets.preflight_folder(empty)
            self.assertIn("学習に使えるファイル", str(cm.exception))

    def test_preflight_refuses_missing_folder(self):
        # 存在しないフォルダは、無いと分かる理由で拒否する
        with tempfile.TemporaryDirectory() as tmp:
            missing = os.path.join(tmp, "no_such_dir")
            with self.assertRaises(ValueError) as cm:
                datasets.preflight_folder(missing)
            self.assertIn("フォルダがありません", str(cm.exception))

    def test_preflight_refuses_a_file_path(self):
        # ファイルを渡した時は、フォルダではないとして拒否する（ファイルの読込みは open_dataset の仕事）
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "a.txt")
            Path(f).write_text("x\n", encoding="utf-8")
            with self.assertRaises(ValueError) as cm:
                datasets.preflight_folder(f)
            self.assertIn("フォルダではありません", str(cm.exception))

    def test_open_dataset_missing_path_still_raises_oserror(self):
        # 既存の挙動: 無いパスを open_dataset に渡すと OSError のまま（事前検査の追加で変わらない）
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(OSError):
                datasets.open_dataset(os.path.join(tmp, "no_such_dir"))


if __name__ == "__main__":
    unittest.main()
