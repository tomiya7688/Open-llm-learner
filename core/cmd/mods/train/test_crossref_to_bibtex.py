#!/usr/bin/env python3
# 書誌の応答から BibTeX への変換（U3508）の試験: 鍵の作り方、欄の書き方、値の無い欄の省略、波括弧と不正な項目の拒否を確かめる。
# {"責務":{"CrossrefToBibtexTest":"to_bibtex が項目から BibTeX の一件を作り、波括弧や不正な項目を ValueError で拒否することを確かめる"},
#  "処理":["著者の姓と年の鍵（「姓, 名」の形を含む）を確かめる","値の無い欄（著者・年・DOI）を省くことを確かめる","波括弧・型違い・空の題名の拒否を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crossref_to_bibtex  # noqa: E402


class CrossrefToBibtexTest(unittest.TestCase):
    # {"責務":{"test_full_entry":"題名・著者・年・DOI がそろった項目の BibTeX が期待どおりになることを確かめる"},"処理":["二人の著者・年・DOI を持つ項目で作る","鍵と各欄を含む完全な一件と一致することを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_full_entry(self):
        item = {"title": "Deep Learning", "authors": ["Ian Goodfellow", "Yoshua Bengio"],
                "year": 2016, "doi": "10.1000/xyz123"}
        expected = ("@article{Goodfellow2016,\n"
                    "  title = {Deep Learning},\n"
                    "  author = {Ian Goodfellow and Yoshua Bengio},\n"
                    "  year = {2016},\n"
                    "  doi = {10.1000/xyz123}\n"
                    "}")
        self.assertEqual(crossref_to_bibtex.to_bibtex(item), expected)

    # {"責務":{"test_key_from_family_name_with_comma":"「姓, 名」の形の著者から、カンマより前の姓で鍵を作ることを確かめる"},"処理":["姓, 名 の形の著者を一人入れる","鍵の姓の部分が正しいことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_key_from_family_name_with_comma(self):
        item = {"title": "統計", "authors": ["Tanaka, Ichiro"], "year": 1999}
        self.assertTrue(crossref_to_bibtex.to_bibtex(item).startswith("@article{Tanaka1999,\n"))

    # {"責務":{"test_missing_author_and_year_omitted":"著者と年が無い時に鍵を anon と nd にし、その欄を書かないことを確かめる（境界）"},"処理":["著者を None、年を空文字にして作る","鍵と欄の省略を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_missing_author_and_year_omitted(self):
        item = {"title": "無名の題名", "authors": None, "year": "", "doi": None}
        self.assertEqual(crossref_to_bibtex.to_bibtex(item),
                         "@article{anonnd,\n  title = {無名の題名}\n}")

    # {"責務":{"test_empty_doi_and_blank_names_omitted":"空白だけの DOI と著者名を省くことを確かめる（境界）"},"処理":["DOI を空白だけ、著者を空白と本物の名前にする","DOI の欄が無く、著者は本物の名前だけになることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_empty_doi_and_blank_names_omitted(self):
        item = {"title": "題名", "authors": ["  ", "Taro Yamada"], "year": 2001, "doi": "   "}
        expected = ("@article{Yamada2001,\n"
                    "  title = {題名},\n"
                    "  author = {Taro Yamada},\n"
                    "  year = {2001}\n"
                    "}")
        self.assertEqual(crossref_to_bibtex.to_bibtex(item), expected)

    # {"責務":{"test_year_as_digit_string":"4 桁の数字の文字列の年が整数と同じに扱われることを確かめる"},"処理":["年を \"2010\" の文字列で作る","年の欄が 2010 になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_year_as_digit_string(self):
        item = {"title": "題名", "authors": ["A B"], "year": "2010"}
        self.assertIn("  year = {2010}", crossref_to_bibtex.to_bibtex(item))

    # {"責務":{"test_year_boundaries":"年の範囲の両端 1000 と 9999 が受け付けられることを確かめる（境界）"},"処理":["年 1000 と 9999 で作る","鍵の年の部分が一致することを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_year_boundaries(self):
        base = {"title": "題名", "authors": ["Sato"]}
        self.assertTrue(crossref_to_bibtex.to_bibtex(dict(base, year=1000)).startswith("@article{Sato1000,"))
        self.assertTrue(crossref_to_bibtex.to_bibtex(dict(base, year=9999)).startswith("@article{Sato9999,"))

    # {"責務":{"test_reject_braces":"題名・著者・DOI に波括弧がある時に ValueError で拒否することを確かめる"},"処理":["題名・著者・DOI のそれぞれに { と } を入れる","どれも ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_braces(self):
        with self.assertRaises(ValueError):
            crossref_to_bibtex.to_bibtex({"title": "a{b", "authors": ["A"], "year": 2000})
        with self.assertRaises(ValueError):
            crossref_to_bibtex.to_bibtex({"title": "題名", "authors": ["A}"], "year": 2000})
        with self.assertRaises(ValueError):
            crossref_to_bibtex.to_bibtex({"title": "題名", "authors": ["A"], "year": 2000, "doi": "10.1/{x}"})

    # {"責務":{"test_reject_bad_title":"空の題名・空白だけの題名・文字列でない題名を ValueError で拒否することを確かめる"},"処理":["題名を空文字・空白・None にする","どれも ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_bad_title(self):
        for bad in ("", "   ", None, 123):
            with self.subTest(title=bad):
                with self.assertRaises(ValueError):
                    crossref_to_bibtex.to_bibtex({"title": bad, "authors": ["A"], "year": 2000})

    # {"責務":{"test_reject_bad_year_and_authors":"年の範囲外・bool の年・文字列の著者列・要素の型違いを ValueError で拒否することを確かめる（境界）"},"処理":["年 999・10000・True を試す","著者を文字列そのもの・数を含む列にする","どれも ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_bad_year_and_authors(self):
        base = {"title": "題名", "authors": ["A"]}
        for bad_year in (999, 10000, True, "20x0"):
            with self.subTest(year=bad_year):
                with self.assertRaises(ValueError):
                    crossref_to_bibtex.to_bibtex(dict(base, year=bad_year))
        with self.assertRaises(ValueError):
            crossref_to_bibtex.to_bibtex({"title": "題名", "authors": "A B", "year": 2000})
        with self.assertRaises(ValueError):
            crossref_to_bibtex.to_bibtex({"title": "題名", "authors": ["A", 3], "year": 2000})

    # {"責務":{"test_reject_non_dict_item":"項目が辞書でない時に ValueError で拒否することを確かめる"},"処理":["文字列と列を項目として渡す","ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_non_dict_item(self):
        with self.assertRaises(ValueError):
            crossref_to_bibtex.to_bibtex("題名")
        with self.assertRaises(ValueError):
            crossref_to_bibtex.to_bibtex([("title", "題名")])


if __name__ == "__main__":
    unittest.main()
