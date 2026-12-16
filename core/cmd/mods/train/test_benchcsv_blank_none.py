#!/usr/bin/env python3
# 評価の比較表の CSV 書き出し（benchcsv）で、文字列の列の None が空欄になることを確かめる試験。数の列の扱いは変えないことも確かめる。
# {"責務":{"BenchCsvBlankNoneTest":"文字列の列の None を空欄にし、数の列と他の値は変えないことを確かめる"},
#  "処理":["文字列の列が None の行を作る","CSV の欄を読み戻して空欄と \"None\" でないことを見る","数の列の None は従来どおり拒否されることを見る"],
#  "引数":[],"戻り値":[],"副作用":"無し"}
import csv
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import benchcsv  # noqa: E402
import trainer  # noqa: E402


def result_with(**overrides):
    # {"責務":{"result_with":"比較表の一行の項目を上書きした、一行だけの比較表の結果を作る"},
    #  "処理":["一行目の既定値を作る","引数の項目で上書きする"],
    #  "引数":{"overrides":"上書きする項目（キーワード引数）"},
    #  "戻り値":"比較表の結果の辞書",
    #  "副作用":"無し"}
    row = {"model_dir": "models/a", "perplexity": 1.5, "loss": 0.25, "count": 10,
           "dataset_sha256": "bb" * 32}
    row.update(overrides)
    return {"best": row["model_dir"], "rows": [row]}


class BenchCsvBlankNoneTest(unittest.TestCase):
    def _parsed_row(self, result):
        # {"責務":{"_parsed_row":"CSV の文字列を読み戻し、最初のデータ行を返す"},
        #  "処理":["csv で読み戻す","二行目（最初のデータ行）を返す"],
        #  "引数":{"result":"比較表の結果"},
        #  "戻り値":"データ行の欄のリスト",
        #  "副作用":"無し",
        #  "エラー":"無し"}
        text = benchcsv.rows_to_csv(result)
        return list(csv.reader(io.StringIO(text)))[1]

    def test_none_model_dir_is_blank(self):
        # {"責務":{"test_none_model_dir_is_blank":"成果物のフォルダが None の時に空欄になり、\"None\" と書かれないことを確かめる"}}
        parsed = self._parsed_row(result_with(model_dir=None))
        self.assertEqual(parsed[1], "")
        self.assertNotIn("None", parsed)

    def test_none_dataset_sha256_is_blank(self):
        # {"責務":{"test_none_dataset_sha256_is_blank":"文章の指紋が None の時に空欄になることを確かめる"}}
        parsed = self._parsed_row(result_with(dataset_sha256=None))
        self.assertEqual(parsed[5], "")
        self.assertNotIn("None", parsed)

    def test_text_cell_none_is_empty_and_others_unchanged(self):
        # {"責務":{"test_text_cell_none_is_empty_and_others_unchanged":"text_cell が None を空にし、文字列と数をそのまま文字列にすることを確かめる"}}
        self.assertEqual(benchcsv.text_cell(None), "")
        self.assertEqual(benchcsv.text_cell("models/a"), "models/a")
        self.assertEqual(benchcsv.text_cell(""), "")
        self.assertEqual(benchcsv.text_cell(7), "7")

    def test_numeric_columns_keep_existing_behaviour(self):
        # {"責務":{"test_numeric_columns_keep_existing_behaviour":"数の列の値が従来どおり書かれ、None の困惑度・損失は拒否されることを確かめる"}}
        parsed = self._parsed_row(result_with())
        self.assertEqual(parsed[2], "1.5")
        self.assertEqual(parsed[3], "0.25")
        self.assertEqual(parsed[4], "10")
        with self.assertRaises(trainer.InputError):
            benchcsv.rows_to_csv(result_with(perplexity=None))
        with self.assertRaises(trainer.InputError):
            benchcsv.rows_to_csv(result_with(loss=None))


if __name__ == "__main__":
    unittest.main()
