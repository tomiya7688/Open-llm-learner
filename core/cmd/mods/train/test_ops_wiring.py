#!/usr/bin/env python3
# トークナイザの往復検査（tokenizer_roundtrip）と比較表の CSV 書き出し（benchcsv_export）の op の配線の試験。OPS への登録、入力の誤りの拒否、正常な一回の実行を確かめる。
# {"責務":{"OpsWiringTest":"二つの op が OPS に登録され、不正な入力を InputError で拒否し、正しい入力で結果を返すことを確かめる"},
#  "処理":["OPS の登録を見る","tokenizer_roundtrip_op に型の誤りを渡して拒否されることを見る","benchcsv_op に .csv でない出力先を渡して拒否されることを見る","小さな tokenizer.json とデータで往復検査を一度実行する","比較表の結果で CSV を一度書き出す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

# tokenizer_roundtrip の試験と同じ小さな語彙。a・b・c の文字だけを持つ。
VOCAB = {"a": 0, "b": 1, "c": 2, "ab": 3, "abc": 4}
MERGES = ["a b", "ab c"]


def sample_result():
    # {"責務":{"sample_result":"compare_benchmarks の戻り値と同じ形の、一行の比較表を作る"},
    #  "処理":["best と rows を作り、行に五つの項目を入れる"],
    #  "戻り値":"比較表の結果の辞書",
    #  "副作用":"無し"}
    row = {"model_dir": "models/a", "perplexity": 1.5, "loss": 0.4, "count": 10, "dataset_sha256": "aa" * 32}
    return {"best": "models/a", "rows": [row]}


class OpsWiringTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダに tokenizer.json とデータを書き、書き出し先の置き場にする"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.model_dir = self.root / "model"
        self.model_dir.mkdir()
        (self.model_dir / "tokenizer.json").write_text(
            json.dumps({"model": {"type": "BPE", "vocab": VOCAB, "merges": MERGES}}), encoding="utf-8")
        self.dataset = self.root / "data.txt"
        self.dataset.write_text("abc\nab\n", encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_ops_are_registered(self):
        # {"責務":{"test_ops_are_registered":"二つの op 名が OPS に登録され、対応する関数を指すことを確かめる"}}
        self.assertIs(trainer.OPS["tokenizer_roundtrip"], trainer.tokenizer_roundtrip_op)
        self.assertIs(trainer.OPS["benchcsv_export"], trainer.benchcsv_op)

    def test_tokenizer_roundtrip_rejects_wrong_type(self):
        # {"責務":{"test_tokenizer_roundtrip_rejects_wrong_type":"model_dir が文字列でない時に InputError になることを確かめる"}}
        with self.assertRaises(trainer.InputError):
            trainer.tokenizer_roundtrip_op({"model_dir": 123, "dataset": str(self.dataset)})

    def test_benchcsv_rejects_non_csv_path(self):
        # {"責務":{"test_benchcsv_rejects_non_csv_path":".csv で終わらない path を InputError で拒否することを確かめる"}}
        with self.assertRaises(trainer.InputError):
            trainer.benchcsv_op({"result": sample_result(), "path": str(self.root / "bench.txt")})

    def test_tokenizer_roundtrip_runs_once(self):
        # {"責務":{"test_tokenizer_roundtrip_runs_once":"正しい入力で往復検査が一度実行され、語彙に収まる行は ok になることを確かめる"}}
        out = trainer.OPS["tokenizer_roundtrip"]({
            "op": "tokenizer_roundtrip", "model_dir": str(self.model_dir), "dataset": str(self.dataset)})
        self.assertTrue(out["ok"])
        self.assertEqual(out["lines_checked"], 2)
        self.assertEqual(out["mismatches"], 0)

    def test_benchcsv_export_runs_once(self):
        # {"責務":{"test_benchcsv_export_runs_once":"正しい入力で CSV が一度書かれ、パスと行数が返ることを確かめる"}}
        path = self.root / "bench.csv"
        out = trainer.OPS["benchcsv_export"]({"op": "benchcsv_export", "result": sample_result(), "path": str(path)})
        self.assertEqual(out, {"path": str(path), "rows": 1})
        self.assertTrue(path.is_file())


if __name__ == "__main__":
    unittest.main()
