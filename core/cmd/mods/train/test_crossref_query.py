# 書誌検索の要求の組立と応答の解析（crossref_query.py）の試験（U3502）。要求の文字列、拒否の条件、応答の解析を確かめる。
import json
import unittest

import crossref_query


# {"責務":{"BuildQueryTest":"検索語の組立と、空・長すぎ・制御文字・件数の拒否を確かめる"}}
class BuildQueryTest(unittest.TestCase):

    # {"責務":{"test_title_author_rows":"題名・著者・件数が問い合わせ文字列に入り、順序が決まっていることを確かめる"}}
    def test_title_author_rows(self):
        q = crossref_query.build_query("Open Learning", "Tomiya", 5)
        self.assertEqual(q, "query.bibliographic=Open+Learning&query.author=Tomiya&rows=5")

    # {"責務":{"test_empty_author_is_omitted":"著者が空文字なら query.author を付けないことを確かめる"}}
    def test_empty_author_is_omitted(self):
        q = crossref_query.build_query("Title", "", 1)
        self.assertNotIn("query.author", q)
        self.assertIn("rows=1", q)

    # {"責務":{"test_special_characters_are_encoded":"& や = を含む題名が URL の形に符号化されることを確かめる"}}
    def test_special_characters_are_encoded(self):
        q = crossref_query.build_query("A&B=C", None, 2)
        self.assertIn("query.bibliographic=A%26B%3DC", q)

    # {"責務":{"test_no_personal_contact_in_query":"メールアドレスの形や mailto が要求に入らないことを確かめる"}}
    def test_no_personal_contact_in_query(self):
        q = crossref_query.build_query("Title", "Author", 3)
        self.assertNotIn("mailto", q)
        self.assertNotIn("@", q)

    # {"責務":{"test_empty_title_raises":"空の題名が ValueError になることを確かめる"}}
    def test_empty_title_raises(self):
        with self.assertRaises(ValueError):
            crossref_query.build_query("   ", "", 1)

    # {"責務":{"test_too_long_title_raises":"上限を超える題名が ValueError になることを確かめる"}}
    def test_too_long_title_raises(self):
        with self.assertRaises(ValueError):
            crossref_query.build_query("x" * 301, "", 1)

    # {"責務":{"test_title_at_limit_ok":"ちょうど上限の長さの題名は受け付けることを確かめる"}}
    def test_title_at_limit_ok(self):
        q = crossref_query.build_query("x" * 300, "", 1)
        self.assertIn("rows=1", q)

    # {"責務":{"test_control_character_raises":"改行などの制御文字を含む語が ValueError になることを確かめる"}}
    def test_control_character_raises(self):
        with self.assertRaises(ValueError):
            crossref_query.build_query("Line\nBreak", "", 1)
        with self.assertRaises(ValueError):
            crossref_query.build_query("Title", "Tab\tName", 1)

    # {"責務":{"test_rows_range":"件数の 0・101・bool・文字列が ValueError になり、1 と 100 は通ることを確かめる"}}
    def test_rows_range(self):
        self.assertIn("rows=100", crossref_query.build_query("T", "", 100))
        for bad in (0, 101, True, "5", 2.0):
            with self.assertRaises(ValueError):
                crossref_query.build_query("T", "", bad)

    # {"責務":{"test_non_string_title_raises":"題名が文字列でなければ ValueError になることを確かめる"}}
    def test_non_string_title_raises(self):
        with self.assertRaises(ValueError):
            crossref_query.build_query(123, "", 1)


# 応答の JSON を作る。items は応答の message.items に入れる値。
def _resp(items):
    return json.dumps({"status": "ok", "message": {"items": items}})


# {"責務":{"ParseResponseTest":"Crossref の応答の解析と、欠けた項目の空化、不正な応答の拒否を確かめる"}}
class ParseResponseTest(unittest.TestCase):

    # {"責務":{"test_full_item":"全ての項目がある応答が title・authors・year・doi に変換されることを確かめる"}}
    def test_full_item(self):
        text = _resp([{
            "title": ["A Study"],
            "author": [{"family": "Yamada", "given": "Taro"}, {"family": "Sato", "given": "Hana"}],
            "issued": {"date-parts": [[2020, 4]]},
            "DOI": "10.1000/xyz",
        }])
        self.assertEqual(crossref_query.parse_response(text), [{
            "title": "A Study",
            "authors": ["Yamada, Taro", "Sato, Hana"],
            "year": "2020",
            "doi": "10.1000/xyz",
        }])

    # {"責務":{"test_missing_fields_are_empty":"題名・著者・年・DOI が欠けていれば空として扱うことを確かめる"}}
    def test_missing_fields_are_empty(self):
        out = crossref_query.parse_response(_resp([{}]))
        self.assertEqual(out, [{"title": "", "authors": [], "year": "", "doi": ""}])

    # {"責務":{"test_name_only_author":"姓名が分かれず name だけの著者も名前として残ることを確かめる"}}
    def test_name_only_author(self):
        out = crossref_query.parse_response(_resp([{"author": [{"name": "Some Group"}, {}]}]))
        self.assertEqual(out[0]["authors"], ["Some Group"])

    # {"責務":{"test_title_as_string":"題名が列でなく文字列でも読めることを確かめる"}}
    def test_title_as_string(self):
        out = crossref_query.parse_response(_resp([{"title": "Plain"}]))
        self.assertEqual(out[0]["title"], "Plain")

    # {"責務":{"test_empty_items":"items が空の列なら空の列を返すことを確かめる"}}
    def test_empty_items(self):
        self.assertEqual(crossref_query.parse_response(_resp([])), [])

    # {"責務":{"test_invalid_json_raises":"JSON として不正な文字列が ValueError になることを確かめる"}}
    def test_invalid_json_raises(self):
        with self.assertRaises(ValueError):
            crossref_query.parse_response("{not json")

    # {"責務":{"test_missing_message_raises":"message.items が無い応答が ValueError になることを確かめる"}}
    def test_missing_message_raises(self):
        with self.assertRaises(ValueError):
            crossref_query.parse_response('{"status": "ok"}')
        with self.assertRaises(ValueError):
            crossref_query.parse_response('{"message": {}}')

    # {"責務":{"test_item_not_dict_raises":"items の要素が辞書でなければ ValueError になることを確かめる"}}
    def test_item_not_dict_raises(self):
        with self.assertRaises(ValueError):
            crossref_query.parse_response(_resp(["text"]))

    # {"責務":{"test_non_string_raises":"文字列でない入力が ValueError になることを確かめる"}}
    def test_non_string_raises(self):
        with self.assertRaises(ValueError):
            crossref_query.parse_response(None)


if __name__ == "__main__":
    unittest.main()
