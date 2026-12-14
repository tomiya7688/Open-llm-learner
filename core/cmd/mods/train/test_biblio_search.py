#!/usr/bin/env python3
# 文献の検索（U2901）の試験: BibTeX と CSV の読み取り、大文字小文字を区別しない一致、拒否する入力、境界の値。
# {"責務":{"BiblioSearchTest":"search_biblio が検索語を欄の値に含む項目を返し、不正な入力を ValueError で拒否することを確かめる"},
#  "処理":["BibTeX の題名・著者・年での一致を確かめる","CSV の見出しと鍵の扱いを確かめる","空の検索語・不正な欄・文字列以外の入力の拒否を確かめる","一致が無い時と入れ子の波括弧の境界を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biblio_search  # noqa: E402

# 試験で使う BibTeX の全文（3 件、著者の並びと入れ子の波括弧を含む）
BIBTEX_TEXT = """
@article{smith2020, title = {Deep Learning for Text}, author = {Smith, Jane and Lee, Ken}, year = {2020}},
@book{tanaka1999,
  title = {{Statistics} in Practice},
  author = {Tanaka, Ichiro},
  year = {1999}
}
@inproceedings{kim2021, title = "Graph Methods", author = "Kim, Min", year = 2021}
"""

# 試験で使う CSV の全文（見出しは key・title・author・year）
CSV_TEXT = "key,title,author,year\nc1,Chemistry Basics,Sato Hana,2015\n\nc2,Physics Notes,Yamada Taro,2018\n"


class BiblioSearchTest(unittest.TestCase):
    # {"責務":{"test_bibtex_title_match":"BibTeX の題名で、大文字小文字を区別せず一致する項目を返すことを確かめる"},"処理":["DEEP で検索する","一致した鍵が smith2020 だけであることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_bibtex_title_match_ignores_case(self):
        found = biblio_search.search_biblio(BIBTEX_TEXT, "DEEP", "title")
        self.assertEqual([item["key"] for item in found], ["smith2020"])
        self.assertEqual(found[0]["title"], "Deep Learning for Text")

    # {"責務":{"test_bibtex_author_match_multiple":"著者の欄で複数の項目に一致することを確かめる"},"処理":["著者の一部 'a' で検索する","一致する鍵の並びを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_bibtex_author_matches_several_entries(self):
        found = biblio_search.search_biblio(BIBTEX_TEXT, "a", "author")
        self.assertEqual([item["key"] for item in found], ["smith2020", "tanaka1999"])

    # {"責務":{"test_bibtex_year_and_nested_braces":"年の欄の一致と、入れ子の波括弧が取り除かれた題名を確かめる"},"処理":["年 1999 で検索する","題名から波括弧が除かれていることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_bibtex_year_and_nested_braces_removed(self):
        found = biblio_search.search_biblio(BIBTEX_TEXT, "1999", "year")
        self.assertEqual(found, [{"key": "tanaka1999", "title": "Statistics in Practice",
                                  "author": "Tanaka, Ichiro", "year": "1999"}])

    # {"責務":{"test_csv_header_and_blank_rows":"CSV の見出しで欄を読み、空行を項目にしないことを確かめる"},"処理":["題名 'physics' で検索する","空行を飛ばして鍵 c2 が得られることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_csv_header_and_blank_rows(self):
        found = biblio_search.search_biblio(CSV_TEXT, "physics", "title")
        self.assertEqual([item["key"] for item in found], ["c2"])
        all_hits = biblio_search.search_biblio(CSV_TEXT, "2015", "year")
        self.assertEqual([item["key"] for item in all_hits], ["c1"])

    # {"責務":{"test_no_match_returns_empty":"一致が無い時に空の列を返すことを確かめる（境界）"},"処理":["存在しない語で検索する","空の列が返ることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_no_match_returns_empty_list(self):
        self.assertEqual(biblio_search.search_biblio(BIBTEX_TEXT, "zzz", "title"), [])

    # {"責務":{"test_reject_empty_query":"空の検索語と空白だけの検索語を ValueError で拒否することを確かめる"},"処理":["空文字と空白のみで呼ぶ","両方とも ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_empty_or_blank_query(self):
        with self.assertRaises(ValueError):
            biblio_search.search_biblio(BIBTEX_TEXT, "", "title")
        with self.assertRaises(ValueError):
            biblio_search.search_biblio(BIBTEX_TEXT, "   ", "title")

    # {"責務":{"test_reject_unknown_field":"title・author・year 以外の欄を ValueError で拒否することを確かめる"},"処理":["欄 venue と大文字の Title で呼ぶ","どちらも ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_field_outside_allowed_set(self):
        with self.assertRaises(ValueError):
            biblio_search.search_biblio(BIBTEX_TEXT, "x", "venue")
        with self.assertRaises(ValueError):
            biblio_search.search_biblio(BIBTEX_TEXT, "x", "Title")

    # {"責務":{"test_reject_non_string_input":"入力が文字列でない時に ValueError で拒否することを確かめる"},"処理":["None と bytes を入力にする","どちらも ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_non_string_input(self):
        with self.assertRaises(ValueError):
            biblio_search.search_biblio(None, "x", "title")
        with self.assertRaises(ValueError):
            biblio_search.search_biblio(b"@article{a, title = {x}}", "x", "title")


if __name__ == "__main__":
    unittest.main()
