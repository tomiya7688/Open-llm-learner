#!/usr/bin/env python3
# 評価の表（evaltable）の境界値の試験: 成果物の種類の見分け、空の入力、同じ困惑度の並び、単位（byte・char）の記録。
# {"責務":{"EvalTableEdgeTest":"評価の表が、種類と単位を正しく記録し、空の入力と欠けた成果物を拒否することを確かめる"},
#  "処理":["成果物でないフォルダを拒否する","同じ困惑度の行は model_dir の順に並べる","空の一覧と空の model_dirs を拒否する","存在しないデータを拒否する","SSM の単位を char として記録する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evaltable  # noqa: E402


class EvalTableEdgeTest(unittest.TestCase):
    # {"責務":{"EvalTableEdgeTest":"評価の表の境界値"},"処理":["各境界を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_same_perplexity_is_ordered_by_folder(self):
        # 困惑度が同じなら、model_dir の文字列の順に並べる（結果が毎回同じになる）
        rows = [
            {"model_dir": "b", "kind": "ngram", "perplexity": 2.0, "bytes": 10},
            {"model_dir": "a", "kind": "ngram", "perplexity": 2.0, "bytes": 10},
        ]
        t = evaltable.build_table(rows)
        self.assertEqual([r["model_dir"] for r in t["rows"]], ["a", "b"])
        self.assertEqual(t["best"], "a")

    def test_empty_rows_are_refused(self):
        # 評価する成果物が無い表は作らない
        with self.assertRaises(ValueError):
            evaltable.build_table([])

    def test_empty_model_dirs_are_refused(self):
        # model_dirs が空の一覧、または文字列以外を含むと拒否する
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "d.txt")
            Path(data).write_text("a\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                evaltable.evaluate_all({"dataset": data, "model_dirs": []}, None, None)
            with self.assertRaises(ValueError):
                evaltable.evaluate_all({"dataset": data, "model_dirs": [1]}, None, None)

    def test_missing_dataset_is_refused(self):
        # 存在しないデータは拒否する
        with self.assertRaises(ValueError):
            evaltable.evaluate_all({"dataset": "/nonexistent/x.txt", "model_dirs": ["m"]}, None, None)

    def test_folder_without_artifact_is_not_a_model(self):
        # 成果物の印（ngram.json・ssm.json・config.json）の無いフォルダは言語モデルでない
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                evaltable.kind_of(tmp)

    def test_config_with_unknown_arch_is_not_a_model(self):
        # config.json があっても、arch が未知なら言語モデルとして扱わない
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "config.json").write_text(json.dumps({"arch": "unknown"}), encoding="utf-8")
            with self.assertRaises(ValueError):
                evaltable.kind_of(tmp)

    def test_ssm_unit_is_char(self):
        # SSM の評価は単位 char として記録する（byte と混ぜない）
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "d.txt")
            Path(data).write_text("abc\n", encoding="utf-8")
            model = os.path.join(tmp, "m")
            os.makedirs(model)
            Path(model, "ssm.json").write_text("{}", encoding="utf-8")

            def fake_ssm(_req):
                return {"perplexity": 3.0, "chars": 4}
            res = evaltable.evaluate_all({"dataset": data, "model_dirs": [model]}, None, None, fake_ssm)
            self.assertEqual(res["rows"][0]["unit"], "char")


if __name__ == "__main__":
    unittest.main()


class MatchTableRowTest(unittest.TestCase):
    # {"責務":{"test_bad_match_rows_are_refused":"ラベルが無い・空、真偽値の件数、小数の件数は ValueError で拒否される（U254）"}}
    def test_bad_match_rows_are_refused(self):
        bad_rows = [
            [{"passed": 1, "total": 2}],
            [{"label": "", "passed": 1, "total": 2}],
            [{"label": "x", "passed": True, "total": 2}],
            [{"label": "x", "passed": 1.0, "total": 2}],
            [{"label": "x", "passed": 1, "total": True}],
        ]
        for rows in bad_rows:
            with self.assertRaises(ValueError):
                evaltable.build_match_table(rows)
