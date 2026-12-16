#!/usr/bin/env python3
# コード用の学習データの整形（U3902）の試験。拡張子の言語の印・UTF-8 と NUL の検査・空のパスの拒否を確かめる。
# {"責務":{"CodeDatasetTest":"言語の印の決め方と本文・パスの検査が条件どおりか確かめる"},
#  "処理":["拡張子ごとの言語の印を比べる","大文字の拡張子とパスの区切りを確かめる","NUL・不正な文字・空のパスの ValueError を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import code_dataset  # noqa: E402


class CodeDatasetTest(unittest.TestCase):
    # {"責務":{"CodeDatasetTest":"コードの学習データの言語の印と検査の条件を確かめる"},
    #  "処理":["言語の印を比べる","本文の検査を確かめる","パスの検査を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}

    def test_language_from_extension(self):
        # 表の拡張子は対応する言語になり、表にない拡張子は text になる
        files = [
            {"path": "a.py", "text": "x"},
            {"path": "dir/b.js", "text": "x"},
            {"path": "c.go", "text": "x"},
            {"path": "d.md", "text": "x"},
            {"path": "e.rs", "text": "x"},
            {"path": "noext", "text": "x"},
        ]
        langs = [r["language"] for r in code_dataset.code_records(files)]
        self.assertEqual(langs, ["python", "javascript", "go", "markdown", "text", "text"])

    def test_extension_is_case_insensitive_and_path_separator_aware(self):
        # 拡張子は大文字でも判定し、Windows 風の区切りでも最後の要素から取る
        files = [{"path": "src\\Main.PY", "text": "x"}, {"path": "a.b/c.Go", "text": "x"}]
        langs = [r["language"] for r in code_dataset.code_records(files)]
        self.assertEqual(langs, ["python", "go"])

    def test_record_shape_and_utf8_text(self):
        # レコードは language・path・text の三つで、日本語の本文もそのまま入る
        result = code_dataset.code_records([{"path": "a.py", "text": "print('こんにちは')\n"}])
        self.assertEqual(
            result,
            [{"language": "python", "path": "a.py", "text": "print('こんにちは')\n"}],
        )

    def test_empty_list_and_empty_text(self):
        # 空の列は空の列を返し、空の本文は受け入れる
        self.assertEqual(code_dataset.code_records([]), [])
        self.assertEqual(
            code_dataset.code_records([{"path": "a.md", "text": ""}])[0]["text"], ""
        )

    def test_rejects_nul_and_bad_input(self):
        # NUL を含む本文、str でない本文、空のパス、list でない入力は拒否する
        with self.assertRaises(ValueError):
            code_dataset.code_records([{"path": "a.py", "text": "a\x00b"}])
        with self.assertRaises(ValueError):
            code_dataset.code_records([{"path": "a.py", "text": b"abc"}])
        with self.assertRaises(ValueError):
            code_dataset.code_records([{"path": "a.py", "text": "\ud800"}])
        with self.assertRaises(ValueError):
            code_dataset.code_records([{"path": "", "text": "x"}])
        with self.assertRaises(ValueError):
            code_dataset.code_records({"path": "a.py", "text": "x"})


    def test_empty_file_list_and_very_long_text(self):
        # 空の列は空を返し、20万字の本文は切らずに一件のレコードとして残す（境界: 空と極端に長い入力）
        self.assertEqual(code_dataset.code_records([]), [])
        long_text = "x = 1\n" * 30000
        result = code_dataset.code_records([{"path": "big.py", "text": long_text}])
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["language"], "python")
        self.assertEqual(len(result[0]["text"]), len(long_text))

    def test_invalid_types_are_rejected(self):
        # 入力の要素が dict でない、パスが無い、パスが str でない時は ValueError
        with self.assertRaises(ValueError):
            code_dataset.code_records(["a.py"])
        with self.assertRaises(ValueError):
            code_dataset.code_records([{"text": "x"}])
        with self.assertRaises(ValueError):
            code_dataset.code_records([{"path": None, "text": "x"}])


if __name__ == "__main__":
    unittest.main()
