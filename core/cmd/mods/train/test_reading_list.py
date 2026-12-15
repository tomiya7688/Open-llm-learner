#!/usr/bin/env python3
# 読書の一覧（reading_list）の試験: 重複した書名、重複を除いた著者順の一覧、著者別の件数、読了件数、見出しと列数の検査、不正な入力の ValueError。
# {"責務":{"ReadingListTest":"summarize_reading が CSV を正しく読み、設計どおりに集計し、不正な入力を ValueError で止めることを確かめる"},
#  "処理":["重複した書名と重複を除いた一覧を確かめる","著者順と著者別の件数を確かめる","読了日の有無と読了件数を確かめる","空白・空行・引用符付きの CSV を確かめる","見出し・列数・空の値・不正な日付を ValueError にすることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reading_list  # noqa: E402

SAMPLE = (
    "書名,著者,読了日\n"
    "吾輩は猫である,夏目漱石,2026-01-10\n"
    "こころ,夏目漱石,\n"
    "吾輩は猫である,夏目漱石,2026-02-01\n"
    "羅生門,芥川龍之介,2026-03-05\n"
)


class ReadingListTest(unittest.TestCase):
    # {"責務":{"ReadingListTest":"読書の一覧の試験"},"処理":["CSV の集計結果を確かめる","不正な CSV の例外を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_duplicate_titles(self):
        # {"責務":{"test_duplicate_titles":"重複した書名だけが一覧に入ることを確かめる"},"処理":["同じ書名が二行以上ある書名を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        out = reading_list.summarize_reading(SAMPLE)
        self.assertEqual(out["duplicate_titles"], ["吾輩は猫である"])

    def test_books_are_deduplicated_and_sorted_by_author(self):
        # {"責務":{"test_books_are_deduplicated_and_sorted_by_author":"重複を除き、著者順（同じ著者なら書名順）に並ぶことを確かめる"},"処理":["書名と著者の組の重複を除く","著者の文字列の順に並べる"],"引数":[],"戻り値":[],"副作用":{}}
        # 文字列の順（コードポイント順）。「夏」(U+590F) は「芥」(U+82A5) より前
        out = reading_list.summarize_reading(SAMPLE)
        self.assertEqual(out["books"], [
            {"書名": "こころ", "著者": "夏目漱石"},
            {"書名": "吾輩は猫である", "著者": "夏目漱石"},
            {"書名": "羅生門", "著者": "芥川龍之介"},
        ])

    def test_by_author_counts_distinct_books(self):
        # {"責務":{"test_by_author_counts_distinct_books":"著者別の件数が重複を除いた本で数えられることを確かめる"},"処理":["同じ本が二行あっても 1 冊として数える"],"引数":[],"戻り値":[],"副作用":{}}
        out = reading_list.summarize_reading(SAMPLE)
        self.assertEqual(out["by_author"], {"夏目漱石": 2, "芥川龍之介": 1})
        self.assertEqual(list(out["by_author"].keys()), ["夏目漱石", "芥川龍之介"])

    def test_read_count_counts_rows_with_date(self):
        # {"責務":{"test_read_count_counts_rows_with_date":"読了日のある行の数が読了件数になることを確かめる"},"処理":["重複の前の行で数える（3 行）"],"引数":[],"戻り値":[],"副作用":{}}
        out = reading_list.summarize_reading(SAMPLE)
        self.assertEqual(out["read_count"], 3)

    def test_without_read_date_column(self):
        # {"責務":{"test_without_read_date_column":"読了日の列が無い時は読了件数が 0 になることを確かめる"},"処理":["書名と著者だけの CSV を読む"],"引数":[],"戻り値":[],"副作用":{}}
        out = reading_list.summarize_reading("書名,著者\n走れメロス,太宰治\n")
        self.assertEqual(out["read_count"], 0)
        self.assertEqual(out["duplicate_titles"], [])
        self.assertEqual(out["by_author"], {"太宰治": 1})

    def test_quoted_fields_blank_lines_and_spaces(self):
        # {"責務":{"test_quoted_fields_blank_lines_and_spaces":"引用符付きのセル・空行・前後の空白を正しく扱うことを確かめる"},"処理":["カンマを含む書名を引用符で囲む","空行を読み飛ばす","前後の空白を除いて重複を判定する"],"引数":[],"戻り値":[],"副作用":{}}
        text = (
            "書名,著者,読了日\n"
            "\n"
            '"新版, 注釈付き",夏目漱石,\n'
            " 羅生門 , 芥川龍之介 ,2026-03-05\n"
            "羅生門,芥川龍之介,\n"
        )
        out = reading_list.summarize_reading(text)
        self.assertEqual(out["books"], [
            {"書名": "新版, 注釈付き", "著者": "夏目漱石"},
            {"書名": "羅生門", "著者": "芥川龍之介"},
        ])
        self.assertEqual(out["duplicate_titles"], ["羅生門"])
        self.assertEqual(out["read_count"], 1)

    def test_column_order_does_not_matter(self):
        # {"責務":{"test_column_order_does_not_matter":"見出しの列の順が変わっても読めることを確かめる"},"処理":["著者を先頭にした CSV を読む"],"引数":[],"戻り値":[],"副作用":{}}
        out = reading_list.summarize_reading("著者,書名\n太宰治,走れメロス\n")
        self.assertEqual(out["books"], [{"書名": "走れメロス", "著者": "太宰治"}])

    def test_empty_body(self):
        # {"責務":{"test_empty_body":"見出しだけの CSV は空の結果になることを確かめる"},"処理":["見出し行だけを読む"],"引数":[],"戻り値":[],"副作用":{}}
        out = reading_list.summarize_reading("書名,著者\n")
        self.assertEqual(out, {"duplicate_titles": [], "books": [], "by_author": {}, "read_count": 0})

    def test_invalid_inputs_raise_value_error(self):
        # {"責務":{"test_invalid_inputs_raise_value_error":"不正な CSV が ValueError になることを確かめる"},"処理":["str でない・空・見出しの欠け・列数の違い・空の書名や著者・不正な日付を順に渡す"],"引数":[],"戻り値":[],"副作用":{}}
        cases = [
            None,
            ["書名", "著者"],
            "",
            "書名,ISBN\n吾輩は猫である,1\n",
            "書名,著者\n吾輩は猫である\n",
            "書名,著者\n吾輩は猫である,夏目漱石,extra\n",
            "書名,著者\n,夏目漱石\n",
            "書名,著者\n吾輩は猫である,\n",
            "書名,著者,読了日\n吾輩は猫である,夏目漱石,2026/01/10\n",
            "書名,著者,読了日\n吾輩は猫である,夏目漱石,2026-02-30\n",
            "書名,書名,著者\n吾輩は猫である,吾輩は猫である,夏目漱石\n",
        ]
        for text in cases:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    reading_list.summarize_reading(text)


if __name__ == "__main__":
    unittest.main()
