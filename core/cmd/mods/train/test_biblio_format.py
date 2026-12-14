#!/usr/bin/env python3
# 文献の参考文献行の作成（U2902）の試験: 書式の組立て、著者の連結、掲載先の省略、拒否する項目、年の境界。
# {"責務":{"BiblioFormatTest":"format_reference が「著者（年）．題名．掲載先．」の一行を作り、不正な項目を ValueError で拒否することを確かめる"},
#  "処理":["著者と掲載先がある時の一行を確かめる","掲載先と著者が無い時の形を確かめる","題名・年・著者・項目の型の拒否を確かめる","年の境界 1000 と 9999 を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biblio_format  # noqa: E402


class BiblioFormatTest(unittest.TestCase):
    # {"責務":{"test_full_reference_with_venue":"著者・年・題名・掲載先がそろった時の一行を確かめる"},"処理":["二人の著者と掲載先を持つ項目で作る","期待する一行と完全に一致することを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_full_reference_with_venue(self):
        item = {"title": "深層学習入門", "authors": ["山田太郎", "佐藤花子"], "year": 2020, "venue": "情報学報"}
        self.assertEqual(biblio_format.format_reference(item),
                         "山田太郎、佐藤花子（2020）．深層学習入門．情報学報．")

    # {"責務":{"test_venue_omitted_when_missing":"掲載先が無い時は掲載先の部分を省くことを確かめる"},"処理":["掲載先を省いた項目で作る","掲載先の区切りが付かないことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_venue_omitted_when_missing(self):
        item = {"title": "統計入門", "authors": ["田中一郎"], "year": 1999}
        self.assertEqual(biblio_format.format_reference(item), "田中一郎（1999）．統計入門．")

    # {"責務":{"test_empty_venue_is_omitted":"掲載先が空文字や空白だけの時も省くことを確かめる（境界）"},"処理":["venue を空文字と空白にして作る","どちらも掲載先の部分が無いことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_empty_venue_is_omitted(self):
        base = {"title": "題名", "authors": ["A"], "year": 2001}
        self.assertEqual(biblio_format.format_reference(dict(base, venue="")), "A（2001）．題名．")
        self.assertEqual(biblio_format.format_reference(dict(base, venue="  ")), "A（2001）．題名．")

    # {"責務":{"test_no_authors_starts_with_year":"著者が空の時は年から始まる一行になることを確かめる（境界）"},"処理":["authors を空の列で作る","「（年）．題名．」の形になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_no_authors_starts_with_year(self):
        item = {"title": "無著者の題名", "authors": [], "year": 2010}
        self.assertEqual(biblio_format.format_reference(item), "（2010）．無著者の題名．")

    # {"責務":{"test_reject_bad_title":"空の題名と文字列以外の題名を ValueError で拒否することを確かめる"},"処理":["題名を空白のみと None にする","どちらも ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_bad_title(self):
        with self.assertRaises(ValueError):
            biblio_format.format_reference({"title": "   ", "authors": ["A"], "year": 2000})
        with self.assertRaises(ValueError):
            biblio_format.format_reference({"title": None, "authors": ["A"], "year": 2000})

    # {"責務":{"test_reject_bad_authors":"authors が文字列や要素の型違いの時に ValueError で拒否することを確かめる"},"処理":["authors を文字列にする","要素に数字を含む列にする","どちらも ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_bad_authors(self):
        with self.assertRaises(ValueError):
            biblio_format.format_reference({"title": "t", "authors": "A", "year": 2000})
        with self.assertRaises(ValueError):
            biblio_format.format_reference({"title": "t", "authors": ["A", 3], "year": 2000})

    # {"責務":{"test_reject_bad_year":"4 桁でない年・真偽値・文字列の年を ValueError で拒否することを確かめる"},"処理":["年 999 と 10000 と True と文字列を入れる","すべて ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_bad_year(self):
        for year in (999, 10000, True, "2020"):
            with self.subTest(year=year):
                with self.assertRaises(ValueError):
                    biblio_format.format_reference({"title": "t", "authors": ["A"], "year": year})

    # {"責務":{"test_year_boundaries_and_non_dict":"年の境界 1000 と 9999 が通り、辞書以外の項目を拒否することを確かめる"},"処理":["年 1000 と 9999 で作る","辞書でない項目を ValueError で拒否することを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_year_boundaries_and_non_dict(self):
        self.assertEqual(biblio_format.format_reference({"title": "t", "authors": ["A"], "year": 1000}),
                         "A（1000）．t．")
        self.assertEqual(biblio_format.format_reference({"title": "t", "authors": ["A"], "year": 9999}),
                         "A（9999）．t．")
        with self.assertRaises(ValueError):
            biblio_format.format_reference(["title", "A", 2000])


if __name__ == "__main__":
    unittest.main()
