# 学習結果（評価の比較表）の CSV 書き出しの列検査（V4121）。benchcsv.rows_to_csv と write_csv の列の順・欠損・引用を確かめる。
# {"責務":{"test_result_csv_columns":"比較表の CSV の列順、欠損の拒否、カンマと改行の引用が正しいことを確かめる"},
#  "処理":["列の見出しと値の順を確かめる","項目の欠損と数の不正を拒否することを確かめる","カンマ・改行・引用符を含む値を csv.reader で読み戻して同じ値になることを確かめる","一時フォルダに書いて既存のファイルを上書きしないことを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに CSV を書く（試験の後に消す）"}
import csv
import io
import os
import shutil
import tempfile
import unittest

import benchcsv
import trainer


def _row(**over):
    # {"責務":{"_row":"比較表の一行の既定値を作り、一部の項目だけ差し替える"},
    #  "処理":["既定の五つの項目を作る","引数で渡された項目で上書きする"],
    #  "引数":{"over":"差し替える項目の dict"},"戻り値":"比較表の一行の dict","副作用":"なし"}
    base = {
        "model_dir": "models/a",
        "perplexity": 12.5,
        "loss": 2.25,
        "count": 40,
        "dataset_sha256": "abc123",
    }
    base.update(over)
    return base


def _result(*rows):
    # {"責務":{"_result":"compare_benchmarks の戻り値に近い形（rows の辞書）を作る"},
    #  "処理":["渡された行を rows に入れる"],"引数":{"rows":"比較表の行の並び"},"戻り値":"result の dict","副作用":"なし"}
    return {"rows": list(rows)}


class ResultCsvColumnsTest(unittest.TestCase):
    # {"責務":{"ResultCsvColumnsTest":"学習結果 CSV の列・欠損・引用の試験"},"処理":["見出しと値の並びを確かめる","欠損と不正な数を拒否することを確かめる","引用を読み戻して確かめる"],"引数":{},"戻り値":{},"副作用":{"一時フォルダ":"setUp で作り tearDown で消す"}}

    def setUp(self):
        # {"責務":{"setUp":"試験ごとに一時フォルダを作る"},"処理":["一時フォルダを作る"],"引数":{},"戻り値":"なし","副作用":"一時フォルダを作る"}
        self.dir = tempfile.mkdtemp()

    def tearDown(self):
        # {"責務":{"tearDown":"試験で作った一時フォルダを消す"},"処理":["一時フォルダを再帰的に消す"],"引数":{},"戻り値":"なし","副作用":"一時フォルダを消す"}
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_header_order_is_rank_then_row_keys(self):
        # {"責務":{"test_header_order_is_rank_then_row_keys":"見出し行が rank に続けて ROW_KEYS の順になることを確かめる"}}
        # 見出しは順位・フォルダ・困惑度・損失・件数・指紋の順
        text = benchcsv.rows_to_csv(_result(_row()))
        self.assertEqual(text.splitlines()[0], "rank,model_dir,perplexity,loss,count,dataset_sha256")
        self.assertEqual(benchcsv.HEADER, ["rank", "model_dir", "perplexity", "loss", "count", "dataset_sha256"])

    def test_value_order_matches_header_and_rank_starts_at_one(self):
        # {"責務":{"test_value_order_matches_header_and_rank_starts_at_one":"値の並びが見出しと同じ順で、順位が 1 から付くことを確かめる"}}
        # 各行の値は見出しと同じ順で、順位は 1, 2 と続く
        text = benchcsv.rows_to_csv(_result(_row(), _row(model_dir="models/b", count=7)))
        lines = text.splitlines()
        self.assertEqual(lines[1], "1,models/a,12.5,2.25,40,abc123")
        self.assertEqual(lines[2].split(",")[0], "2")
        self.assertEqual(len(lines), 3)

    def test_text_ends_with_newline_and_uses_lf(self):
        # {"責務":{"test_text_ends_with_newline_and_uses_lf":"書き出した文字列が LF で終わることを確かめる"}}
        # 改行は LF で、末尾も改行で終わる
        text = benchcsv.rows_to_csv(_result(_row()))
        self.assertTrue(text.endswith("\n"))
        self.assertNotIn("\r", text)

    def test_empty_rows_gives_header_only(self):
        # {"責務":{"test_empty_rows_gives_header_only":"行が空の時は見出し行だけになることを確かめる"}}
        # 行が無ければ見出し行だけを書く
        text = benchcsv.rows_to_csv(_result())
        self.assertEqual(text, "rank,model_dir,perplexity,loss,count,dataset_sha256\n")

    def test_missing_key_is_refused_for_each_key(self):
        # {"責務":{"test_missing_key_is_refused_for_each_key":"五つの項目のどれが欠けても拒否されることを確かめる"}}
        # 項目が一つでも欠けた行は書き出さずに拒否する
        for key in benchcsv.ROW_KEYS:
            with self.subTest(key=key):
                row = _row()
                del row[key]
                with self.assertRaises(trainer.InputError):
                    benchcsv.rows_to_csv(_result(row))

    def test_missing_numeric_value_is_refused(self):
        # {"責務":{"test_missing_numeric_value_is_refused":"困惑度や損失が None（欠損）の時に拒否されることを確かめる"}}
        # 数に変換できない欠損は InputError にする
        for key in ("perplexity", "loss"):
            with self.subTest(key=key):
                with self.assertRaises(trainer.InputError):
                    benchcsv.rows_to_csv(_result(_row(**{key: None})))

    def test_non_numeric_text_in_number_column_is_refused(self):
        # {"責務":{"test_non_numeric_text_in_number_column_is_refused":"数の列に数でない文字が入っている時に拒否されることを確かめる"}}
        # 困惑度に文字が入っていれば拒否する
        with self.assertRaises(trainer.InputError):
            benchcsv.rows_to_csv(_result(_row(perplexity="abc")))

    def test_comma_and_newline_are_quoted_and_read_back(self):
        # {"責務":{"test_comma_and_newline_are_quoted_and_read_back":"カンマ・改行・引用符を含む値が引用され、読み戻すと元の値になることを確かめる"}}
        # 特殊文字を含むフォルダ名を CSV で読み戻して、列の数と値が変わらないことを確かめる
        tricky = 'models/a,b\nc"d'
        text = benchcsv.rows_to_csv(_result(_row(model_dir=tricky)))
        back = list(csv.reader(io.StringIO(text)))
        self.assertEqual(len(back), 2)
        self.assertEqual(len(back[1]), len(benchcsv.HEADER))
        self.assertEqual(back[1][1], tricky)
        self.assertEqual(back[1][0], "1")

    def test_write_csv_writes_the_same_text_and_refuses_overwrite(self):
        # {"責務":{"test_write_csv_writes_the_same_text_and_refuses_overwrite":"write_csv が rows_to_csv と同じ内容を書き、既存のファイルを上書きしないことを確かめる"}}
        # 書いた内容は文字列版と同じで、二度目は既存のファイルを壊さずに拒否する
        path = os.path.join(self.dir, "out.csv")
        result = _result(_row(model_dir='x,"y"'))
        out = benchcsv.write_csv({"result": result, "path": path})
        self.assertEqual(out, {"path": path, "rows": 1})
        with open(path, encoding="utf-8", newline="") as f:
            self.assertEqual(f.read(), benchcsv.rows_to_csv(result))
        with self.assertRaises(trainer.InputError):
            benchcsv.write_csv({"result": result, "path": path})


if __name__ == "__main__":
    unittest.main()
