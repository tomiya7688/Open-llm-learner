# 構造化 Target の検査（target_json.py）の試験。JSON の読める・読めない、必要なキー、型、文字列で包まれた target を確かめる。
# {"責務":{"TargetJsonTest":"構造化 Target の検査が、誤りを行番号つきで報告し、正しい行を数えることを確かめる"},
#  "処理":["JSONL を一時フォルダに書く","target_json_check を呼ぶ","ok・errors・valid を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書いて、終わりに消す"}}
import json
import os
import tempfile
import unittest

import target_json


class TargetJsonTest(unittest.TestCase):
    # {"責務":{"setUp":"一時ディレクトリを作る"},"処理":["テストごとに空のフォルダを用意する"],"副作用":{"ファイル":"一時ディレクトリを作る"}}
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()

    # {"責務":{"tearDown":"一時ディレクトリを消す"},"副作用":{"ファイル":"一時ディレクトリを消す"}}
    def tearDown(self):
        self._dir.cleanup()

    # {"責務":{"_write":"JSONL を一時ファイルへ書き、そのパスを返す"},"引数":{"lines":"1 行ごとの文字列の一覧"},"戻り値":"パス"}
    def _write(self, lines):
        path = os.path.join(self._dir.name, "d.jsonl")
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        return path

    # {"責務":{"test_valid_rows_pass":"必要なキーと型が合う行は ok になり、すべて valid に数える"}}
    def test_valid_rows_pass(self):
        path = self._write([
            json.dumps({"input": "a", "target": {"label": "pos", "score": 1}}),
            json.dumps({"input": "b", "target": {"label": "neg", "score": 0.5}}),
        ])
        r = target_json.target_json_check({
            "dataset": path,
            "required_keys": ["label"],
            "types": {"label": "string", "score": "number"},
        })
        self.assertTrue(r["ok"])
        self.assertEqual(r["valid"], 2)
        self.assertEqual(r["errors"], [])

    # {"責務":{"test_target_string_is_parsed":"target が JSON の文字列なら読み直して検査する"}}
    def test_target_string_is_parsed(self):
        path = self._write([json.dumps({"target": json.dumps({"label": "pos"})})])
        r = target_json.target_json_check({"dataset": path, "required_keys": ["label"]})
        self.assertTrue(r["ok"])

    # {"責務":{"test_missing_key_and_type_mismatch_are_reported":"必要なキーの欠けと型の違いを、行番号つきで誤りにする"}}
    def test_missing_key_and_type_mismatch_are_reported(self):
        path = self._write([
            json.dumps({"target": {"score": 1}}),
            json.dumps({"target": {"label": 3}}),
        ])
        r = target_json.target_json_check({
            "dataset": path,
            "required_keys": ["label"],
            "types": {"label": "string"},
        })
        self.assertFalse(r["ok"])
        self.assertEqual(r["valid"], 0)
        self.assertTrue(any("1 行目" in e and "label" in e for e in r["errors"]))
        self.assertTrue(any("2 行目" in e and "string" in e for e in r["errors"]))

    # {"責務":{"test_unreadable_and_non_object_targets_are_reported":"JSON として読めない行と、オブジェクトでない target を誤りにする"}}
    def test_unreadable_and_non_object_targets_are_reported(self):
        path = self._write([
            "{not json",
            json.dumps({"target": [1, 2]}),
            json.dumps({"target": "plain text"}),
            json.dumps({"input": "no target"}),
        ])
        r = target_json.target_json_check({"dataset": path})
        self.assertFalse(r["ok"])
        self.assertEqual(len(r["errors"]), 4)
        self.assertEqual(r["rows"], 4)

    # {"責務":{"test_bool_is_not_a_number":"bool は number として通さない"}}
    def test_bool_is_not_a_number(self):
        path = self._write([json.dumps({"target": {"score": True}})])
        r = target_json.target_json_check({"dataset": path, "types": {"score": "number"}})
        self.assertFalse(r["ok"])

    # {"責務":{"test_bad_arguments_are_invalid":"未知の型名・不正な required_keys・空のデータは ValueError になる"}}
    def test_bad_arguments_are_invalid(self):
        path = self._write([json.dumps({"target": {"a": 1}})])
        with self.assertRaises(ValueError):
            target_json.target_json_check({"dataset": path, "types": {"a": "date"}})
        with self.assertRaises(ValueError):
            target_json.target_json_check({"dataset": path, "required_keys": "a"})
        empty = self._write([" "])
        with self.assertRaises(ValueError):
            target_json.target_json_check({"dataset": empty})


if __name__ == "__main__":
    unittest.main()
