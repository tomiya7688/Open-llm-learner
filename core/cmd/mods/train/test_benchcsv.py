#!/usr/bin/env python3
# 評価の比較表の CSV 書き出し（benchcsv）の試験。見出し・順位・値の書式、引用符、入力の誤りの拒否、上書きの拒否を確かめる。
# {"責務":{"BenchCsvTest":"CSV の内容、項目の欠落・rows の欠落の拒否、書き出し先の検査（拡張子・親フォルダ・既存ファイル）を確かめる"},
#  "処理":["二行の比較表の結果を作る","CSV の見出し・順位・値を見る","入力の誤りが trainer.InputError で拒否されることを見る","書き出し先の誤りと既存ファイルの拒否を見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import csv
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import benchcsv  # noqa: E402
import trainer  # noqa: E402

HEADER = "rank,model_dir,perplexity,loss,count,dataset_sha256"


def sample_result(model_dirs=("models/a", "models/b")):
    # {"責務":{"sample_result":"compare_benchmarks の戻り値と同じ形の、二行の比較表を作る"},
    #  "処理":["困惑度の昇順に二行を並べる","各行に五つの項目を入れる"],
    #  "引数":{"model_dirs":"二つの成果物のフォルダ"},"戻り値":"比較表の結果の辞書",
    #  "副作用":"無し"}
    rows = [
        {"model_dir": model_dirs[0], "perplexity": 1.5, "loss": 0.1234567890123, "count": 10,
         "dataset_sha256": "aa" * 32},
        {"model_dir": model_dirs[1], "perplexity": 2.25, "loss": 0.8, "count": 10,
         "dataset_sha256": "aa" * 32},
    ]
    return {"best": rows[0]["model_dir"], "rows": rows}


class BenchCsvTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダを作り、書き出し先の置き場にする"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_rows_to_csv_has_exact_header_and_values(self):
        # {"責務":{"test_rows_to_csv_has_exact_header_and_values":"見出しが一致し、順位と値が正しく並ぶことを確かめる"}}
        text = benchcsv.rows_to_csv(sample_result())
        lines = text.split("\n")
        self.assertEqual(lines[0], HEADER)
        self.assertTrue(text.endswith("\n"))
        self.assertNotIn("\r", text)
        parsed = list(csv.reader(io.StringIO(text)))
        self.assertEqual(parsed[1], ["1", "models/a", "1.5", "0.1234567890123", "10", "aa" * 32])
        self.assertEqual(parsed[2], ["2", "models/b", "2.25", "0.8", "10", "aa" * 32])
        self.assertEqual(len(parsed), 3)

    def test_comma_in_model_dir_is_quoted(self):
        # {"責務":{"test_comma_in_model_dir_is_quoted":"カンマを含むフォルダ名が引用符で囲まれ、読み戻すと同じ文字列になることを確かめる"}}
        name = "models/a,b"
        text = benchcsv.rows_to_csv(sample_result(model_dirs=(name, "models/c")))
        self.assertIn('"models/a,b"', text)
        parsed = list(csv.reader(io.StringIO(text)))
        self.assertEqual(parsed[1][1], name)

    def test_missing_key_in_row_is_refused(self):
        # {"責務":{"test_missing_key_in_row_is_refused":"行の項目が一つでも欠けると trainer.InputError になることを確かめる"}}
        result = sample_result()
        del result["rows"][1]["loss"]
        with self.assertRaises(trainer.InputError):
            benchcsv.rows_to_csv(result)

    def test_missing_rows_is_refused(self):
        # {"責務":{"test_missing_rows_is_refused":"rows が無い・配列でない時に trainer.InputError になることを確かめる"}}
        with self.assertRaises(trainer.InputError):
            benchcsv.rows_to_csv({"best": "models/a"})
        with self.assertRaises(trainer.InputError):
            benchcsv.rows_to_csv({"rows": "not-a-list"})

    def test_write_csv_writes_file_and_returns_rows(self):
        # {"責務":{"test_write_csv_writes_file_and_returns_rows":"ファイルが書かれ、読み戻すと二行あり、戻り値の行数が二であることを確かめる"}}
        path = self.root / "bench.csv"
        out = benchcsv.write_csv({"result": sample_result(), "path": str(path)})
        self.assertEqual(out, {"path": str(path), "rows": 2})
        with open(path, encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["rank"], "1")
        self.assertEqual(rows[1]["model_dir"], "models/b")

    def test_write_csv_refuses_existing_file(self):
        # {"責務":{"test_write_csv_refuses_existing_file":"既存のファイルを上書きせず、中身を残したまま拒否することを確かめる"}}
        path = self.root / "bench.csv"
        path.write_text("keep", encoding="utf-8")
        with self.assertRaises(trainer.InputError):
            benchcsv.write_csv({"result": sample_result(), "path": str(path)})
        self.assertEqual(path.read_text(encoding="utf-8"), "keep")

    def test_write_csv_refuses_wrong_extension(self):
        # {"責務":{"test_write_csv_refuses_wrong_extension":".csv で終わらない出力先を拒否することを確かめる"}}
        with self.assertRaises(trainer.InputError):
            benchcsv.write_csv({"result": sample_result(), "path": str(self.root / "bench.txt")})

    def test_write_csv_refuses_missing_parent(self):
        # {"責務":{"test_write_csv_refuses_missing_parent":"親フォルダが無い出力先を拒否することを確かめる"}}
        path = self.root / "no-such-dir" / "bench.csv"
        with self.assertRaises(trainer.InputError):
            benchcsv.write_csv({"result": sample_result(), "path": str(path)})
        self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
