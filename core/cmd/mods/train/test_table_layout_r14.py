# 表の文字の幅の揃え（U4138）と記録の欠損の集計（U4139）の試験。
# 正しい例、欠損、全角と半角の混在、空の記録、不正入力を確かめる。
# {"責務":{"test_table_layout_r14":"table_layout の幅の数え・表の整形・欠損の集計を、正しい例と不正入力の両方で確かめる"},
#  "処理":["幅の数えを半角・全角・混在の文字列で確かめる","整形した表の各行の幅が列ごとにそろうことを確かめる","欠損（キーが無い・None・空文字）の件数を確かめる","空の記録と不正入力で結果と例外を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（一時フォルダも使わない）"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import table_layout  # noqa: E402


# {"責務":{"TableLayoutTest":"表の幅の揃えと欠損の集計の試験をまとめる"},
#  "処理":["幅の数え方を確かめる","表の整形を確かめる","欠損の集計を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
class TableLayoutTest(unittest.TestCase):

    # {"責務":{"test_display_width_half_and_full":"半角は 1、全角は 2 として数えることを確かめる"},
    #  "処理":["半角のみ・全角のみ・混在の文字列の幅を比べる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"},"エラー":{}}
    def test_display_width_half_and_full(self):
        self.assertEqual(table_layout.display_width("abc"), 3)
        self.assertEqual(table_layout.display_width("日本語"), 6)
        # 全角と半角の混在（"A日B" は 1 + 2 + 1 = 4）
        self.assertEqual(table_layout.display_width("A日B"), 4)
        self.assertEqual(table_layout.display_width(""), 0)

    # {"責務":{"test_display_width_rejects_non_str":"文字列以外の値で TypeError になることを確かめる"},
    #  "処理":["数や None を渡して TypeError を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"},"エラー":{"TypeError":"期待される例外"}}
    def test_display_width_rejects_non_str(self):
        with self.assertRaises(TypeError):
            table_layout.display_width(12)
        with self.assertRaises(TypeError):
            table_layout.display_width(None)

    # {"責務":{"test_align_table_normal":"正しい例で、列の幅がそろった Markdown の表になることを確かめる"},
    #  "処理":["見出しと行を渡して表の文字列を比べる","全行の表示幅が列ごとに同じことを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"},"エラー":{}}
    def test_align_table_normal(self):
        text = table_layout.align_table(["名前", "数"], [["りんご", "3"], ["a", "10"]])
        lines = text.split("\n")
        self.assertEqual(len(lines), 4)
        # 「数」は全角（幅 2）なので、幅 3 の列では空白 1 つで埋まる
        self.assertEqual(lines[0], "| 名前   | 数  |")
        self.assertEqual(lines[1], "| ------ | --- |")
        self.assertEqual(lines[2], "| りんご | 3   |")
        self.assertEqual(lines[3], "| a      | 10  |")

    # {"責務":{"test_align_table_widths_match_mixed":"全角と半角が混ざっても、表示幅で列がそろうことを確かめる"},
    #  "処理":["全角と半角の混在のセルを含む表を作る","各行の表示幅が同じことを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"},"エラー":{}}
    def test_align_table_widths_match_mixed(self):
        text = table_layout.align_table(["項目", "値"], [["A日B", "x"], ["日本", "長い値"]])
        widths = {table_layout.display_width(line) for line in text.split("\n")}
        self.assertEqual(len(widths), 1)

    # {"責務":{"test_align_table_empty_rows":"行が空でも見出しと区切り行だけの表になることを確かめる"},
    #  "処理":["行の無い表を作り、見出しと区切り行の二行になることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"},"エラー":{}}
    def test_align_table_empty_rows(self):
        text = table_layout.align_table(["列"], [])
        self.assertEqual(text, "| 列  |\n| --- |")

    # {"責務":{"test_align_table_rejects_bad_input":"見出しが空・列数違い・非文字列で ValueError になることを確かめる"},
    #  "処理":["見出しが空の場合・行の列数が違う場合・セルが数の場合をそれぞれ渡す"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"},"エラー":{"ValueError":"期待される例外"}}
    def test_align_table_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            table_layout.align_table([], [])
        with self.assertRaises(ValueError):
            table_layout.align_table(["a", "b"], [["1"]])
        with self.assertRaises(ValueError):
            table_layout.align_table(["a"], [[1]])

    # {"責務":{"test_count_missing_normal_and_missing":"キーが無い・None・空文字を欠損として数えることを確かめる"},
    #  "処理":["欠損の印を混ぜた記録で列ごとの件数を比べる","欠損でない値（0 や空白）は数えないことを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"},"エラー":{}}
    def test_count_missing_normal_and_missing(self):
        records = [
            {"名前": "A", "数": 0},
            {"名前": None, "数": ""},
            {"名前": "", "数": " "},
            {"数": 5},
        ]
        result = table_layout.count_missing(records, ["名前", "数"])
        self.assertEqual(result, [("名前", 3), ("数", 1)])

    # {"責務":{"test_count_missing_empty_records":"空の記録では、すべての列の件数が 0 になることを確かめる"},
    #  "処理":["記録が空の一覧の時の結果を比べる","列が空の時は空の表になることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"},"エラー":{}}
    def test_count_missing_empty_records(self):
        self.assertEqual(table_layout.count_missing([], ["a", "b"]), [("a", 0), ("b", 0)])
        self.assertEqual(table_layout.count_missing([{"a": None}], []), [])

    # {"責務":{"test_count_missing_rejects_bad_input":"記録が dict でない・列名が文字列でない時に ValueError になることを確かめる"},
    #  "処理":["記録に文字列を混ぜた場合と、列名に数を渡した場合を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"},"エラー":{"ValueError":"期待される例外"}}
    def test_count_missing_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            table_layout.count_missing(["not a dict"], ["a"])
        with self.assertRaises(ValueError):
            table_layout.count_missing([{"a": 1}], [1])


if __name__ == "__main__":
    unittest.main()
