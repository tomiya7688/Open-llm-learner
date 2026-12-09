#!/usr/bin/env python3
# 複数列の Contract の検査（contract_columns.py）の試験。列の欠け、型の違い、不正な Contract、空のデータを確かめる。
# {"責務":{"ContractColumnsTest":"複数列の Contract の検査が、列の欠けと型の違いを行番号つきで報告することを確かめる"},
#  "処理":["正しい行が ok になる","列の欠けと型の違いを行番号つきで誤りにする","不正な Contract と空のデータを拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書いて、終わりに消す"}}
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contract_columns  # noqa: E402

CONTRACT = {"inputs": {"text": {"type": "string"}, "rating": {"type": "number"}},
            "targets": {"label": {"type": "string"}}}


class ContractColumnsTest(unittest.TestCase):
    # {"責務":{"ContractColumnsTest":"複数列の Contract の検査"},"処理":["各検査の振る舞いを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def _write(self, tmp, rows):
        path = os.path.join(tmp, "d.jsonl")
        Path(path).write_text("\n".join(rows) + "\n", encoding="utf-8")
        return path

    def test_valid_rows_pass(self):
        # 必要な列が型どおりにあれば ok になり、すべて valid に数える
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, [json.dumps({"text": "良い", "rating": 5, "label": "pos"})])
            r = contract_columns.contract_check({"dataset": path, "contract": CONTRACT})
            self.assertTrue(r["ok"])
            self.assertEqual(r["valid"], 1)

    def test_missing_and_mistyped_columns_are_reported(self):
        # 列の欠けと型の違いを、行番号つきで誤りにする（bool は number にしない）
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, [
                json.dumps({"text": "a", "label": "pos"}),
                json.dumps({"text": "b", "rating": True, "label": "neg"}),
            ])
            r = contract_columns.contract_check({"dataset": path, "contract": CONTRACT})
            self.assertFalse(r["ok"])
            self.assertEqual(r["valid"], 0)
            self.assertTrue(any("1 行目" in e and "rating" in e for e in r["errors"]))
            self.assertTrue(any("2 行目" in e and "number" in e for e in r["errors"]))

    def test_image_column_is_checked_like_image_preflight(self):
        # image 型の列は、矩形・4 の倍数・0〜255 の画素のときだけ通る
        contract = {"inputs": {"image": {"type": "image"}}, "targets": {"label": {"type": "string"}}}
        good = [[0] * 4 for _ in range(4)]
        odd = [[0] * 3 for _ in range(3)]
        bad_value = [[300] * 4 for _ in range(4)]
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, [
                json.dumps({"image": good, "label": "a"}),
                json.dumps({"image": odd, "label": "b"}),
                json.dumps({"image": bad_value, "label": "c"}),
            ])
            r = contract_columns.contract_check({"dataset": path, "contract": contract})
            self.assertEqual(r["valid"], 1)
            self.assertFalse(r["ok"])
            self.assertTrue(any("2 行目" in e and "image" in e for e in r["errors"]))
            self.assertTrue(any("3 行目" in e and "image" in e for e in r["errors"]))

    def test_invalid_contract_is_refused(self):
        # 列が無い・型名が未知の Contract は ValueError
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, [json.dumps({"text": "a"})])
            with self.assertRaises(ValueError):
                contract_columns.contract_check({"dataset": path, "contract": {"inputs": {}, "targets": {"label": {"type": "string"}}}})
            with self.assertRaises(ValueError):
                contract_columns.contract_check({"dataset": path, "contract": {"inputs": {"text": {"type": "date"}}, "targets": {"label": {"type": "string"}}}})

    def test_unreadable_and_non_object_rows_are_reported(self):
        # JSON として読めない行と、オブジェクトでない行は誤りにする
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, ["{broken", json.dumps([1, 2])])
            r = contract_columns.contract_check({"dataset": path, "contract": CONTRACT})
            self.assertFalse(r["ok"])
            self.assertEqual(len(r["errors"]), 2)

    def test_empty_data_is_invalid(self):
        # 空のデータは ValueError
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, ["  "])
            with self.assertRaises(ValueError):
                contract_columns.contract_check({"dataset": path, "contract": CONTRACT})


if __name__ == "__main__":
    unittest.main()
