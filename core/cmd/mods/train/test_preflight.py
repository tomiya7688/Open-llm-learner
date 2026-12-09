#!/usr/bin/env python3
# Dataset の事前検査の試験: 形式の誤り・空の正解と文・重複・少ないラベル・学習と評価の重なり・読めないデータ。
# {"責務":{"PreflightTest":"Dataset の事前検査が、阻害する誤りと警告を正しく分けることを確かめる"},
#  "処理":["正しいデータが ok になることを確かめる","形式・空の正解・空の文を阻害する誤りにする","重複・少ないラベル・評価の重なりを警告にする","読めないデータを拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import preflight  # noqa: E402


def write(tmp, name, text):
    # {"責務":{"write":"一時フォルダにテキストを書き、パスを返す"},"引数":{"tmp":"フォルダ","name":"ファイル名","text":"内容"},"戻り値":"パス","副作用":{"ファイル":"書く"}}
    path = os.path.join(tmp, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


class PreflightTest(unittest.TestCase):
    # {"責務":{"PreflightTest":"Dataset の事前検査"},"処理":["各検査の振る舞いを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_clean_data_is_ok(self):
        # {"責務":{"test_clean_data_is_ok":"正しいデータが ok になり、件数が数えられることを確かめる"},"処理":["3 ラベルの正しいデータを検査する"],"引数":[],"戻り値":[],"副作用":{}}
        with tempfile.TemporaryDirectory() as tmp:
            p = write(tmp, "d.txt", "pos\tよい\npos\t楽しい\nneg\tつまらない\nneg\t悪い\n")
            rep = preflight.preflight({"dataset": p})
        self.assertTrue(rep["ok"])
        self.assertEqual(rep["rows"], 4)
        self.assertEqual(rep["labels"], {"neg": 2, "pos": 2})
        self.assertEqual(rep["errors"], [])

    def test_malformed_and_empty_fields_are_errors(self):
        # {"責務":{"test_malformed_and_empty_fields_are_errors":"タブの無い行・空の正解・空の文を阻害する誤りにすることを確かめる"},"処理":["三種類の誤りを含むデータを検査する"],"引数":[],"戻り値":[],"副作用":{}}
        with tempfile.TemporaryDirectory() as tmp:
            p = write(tmp, "d.txt", "no tab here\n\tあいう\npos\t  \npos\tよい\n")
            rep = preflight.preflight({"dataset": p})
        self.assertFalse(rep["ok"])
        joined = " ".join(rep["errors"])
        self.assertIn("ラベル<TAB>文", joined)
        self.assertIn("正解（ラベル）が空", joined)
        self.assertIn("文が空", joined)

    def test_duplicates_and_rare_labels_are_warnings(self):
        # {"責務":{"test_duplicates_and_rare_labels_are_warnings":"重複と少ないラベルは警告で、ok は変わらないことを確かめる"},"処理":["同じ行を二度入れ、一件だけのラベルを作る"],"引数":[],"戻り値":[],"副作用":{}}
        with tempfile.TemporaryDirectory() as tmp:
            p = write(tmp, "d.txt", "pos\tよい\npos\tよい\nneg\tつまらない\n")
            rep = preflight.preflight({"dataset": p})
        self.assertTrue(rep["ok"])
        self.assertEqual(rep["duplicates"], 1)
        self.assertTrue(any("同じ行" in w for w in rep["warnings"]))
        self.assertTrue(any("少なすぎ" in w for w in rep["warnings"]))

    def test_overlap_with_reference_is_a_warning(self):
        # {"責務":{"test_overlap_with_reference_is_a_warning":"評価の文が学習の文と一致する数を数えて警告にすることを確かめる"},"処理":["一致する文を一つ含む評価データを作る","leaked の数を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with tempfile.TemporaryDirectory() as tmp:
            train = write(tmp, "train.txt", "pos\tよい\nneg\t悪い\n")
            ref = write(tmp, "test.txt", "pos\tよい\npos\t新しい\n")
            rep = preflight.preflight({"dataset": train, "reference": ref})
        self.assertEqual(rep["leaked"], 1)
        self.assertTrue(any("一致" in w for w in rep["warnings"]))

    def test_long_sequence_is_an_error_when_limit_given(self):
        # {"責務":{"test_long_sequence_is_an_error_when_limit_given":"max_bytes を超える文が阻害する誤りになることを確かめる"},"処理":["上限を超える文を含むデータを検査する","上限の値が不正なら拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with tempfile.TemporaryDirectory() as tmp:
            p = write(tmp, "d.txt", "pos\tabc\nneg\tあいうえお\n")
            rep = preflight.preflight({"dataset": p, "max_bytes": 5})
            self.assertFalse(rep["ok"])
            self.assertTrue(any("バイト" in e for e in rep["errors"]))
            with self.assertRaises(ValueError):
                preflight.preflight({"dataset": p, "max_bytes": 0})

    def test_token_limit_uses_the_counter(self):
        # {"責務":{"test_token_limit_uses_the_counter":"max_tokens が渡された数え方で判定され、数え方が無ければ拒否することを確かめる"},"処理":["文字数を token 数とみなす数え方で上限を超える行を検査する","数え方が無い要求を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with tempfile.TemporaryDirectory() as tmp:
            p = write(tmp, "d.txt", "pos\tabc\nneg\tあ\n")
            rep = preflight.preflight({"dataset": p, "max_tokens": 2}, count_tokens=len)
            self.assertFalse(rep["ok"])
            self.assertEqual(len(rep["errors"]), 1)
            with self.assertRaises(ValueError):
                preflight.preflight({"dataset": p, "max_tokens": 2})

    def test_missing_and_empty_data_are_rejected(self):
        # {"責務":{"test_missing_and_empty_data_are_rejected":"読めないデータと空のデータを拒否することを確かめる"},"処理":["存在しないパス","空のファイル","パスが無い要求"],"引数":[],"戻り値":[],"副作用":{}}
        with tempfile.TemporaryDirectory() as tmp:
            empty = write(tmp, "e.txt", "\n\n")
            with self.assertRaises(ValueError):
                preflight.preflight({"dataset": os.path.join(tmp, "missing.txt")})
            with self.assertRaises(ValueError):
                preflight.preflight({"dataset": empty})
        with self.assertRaises(ValueError):
            preflight.preflight({})


if __name__ == "__main__":
    unittest.main()
