#!/usr/bin/env python3
# 雛形の検索と必須語の試験（第十四陣）: U4134（名前と語の部分一致の検索）、U4136（埋める語の一覧）を確かめる。
# {"責務":{"TemplateSearchR14Test":"template_search の search_templates と required_slots が、設計の全項目どおりに動くことを確かめる"},
#  "処理":["部分一致・大文字小文字の区別なし・一致なしを確かめる","不正な検索語を ValueError で拒否することを確かめる","埋める語の順序・重複なし・未知の名前の拒否を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","通信":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import template_search  # noqa: E402
import templates  # noqa: E402


class TemplateSearchR14Test(unittest.TestCase):
    # {"責務":{"TemplateSearchR14Test":"雛形の検索と必須語の試験"},"処理":["U4134、U4136 の各項目を個別に確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    # --- U4134 検索 ---

    # 名前の一部で検索すると、そのひな形が一覧に入ることを確かめる
    def test_search_matches_name_substring(self):
        self.assertEqual(template_search.search_templates("お礼"), ["お礼状"])

    # 語の一部で検索すると、その語を持つひな形が一覧に入ることを確かめる
    def test_search_matches_slot_substring(self):
        out = template_search.search_templates("期限")
        self.assertEqual(out, ["依頼状"])

    # 複数のひな形に一致する時は、登録の順に並ぶことを確かめる
    def test_search_returns_registration_order(self):
        out = template_search.search_templates("差出人")
        names = list(templates.TEMPLATES.keys())
        self.assertEqual(out, [n for n in names if n in out])
        self.assertIn("お礼状", out)
        self.assertIn("手紙", out)

    # 大文字小文字の違いを無視することを確かめる（英字の語の場合）
    def test_search_is_case_insensitive(self):
        original = templates.TEMPLATES["報告書"]
        templates.TEMPLATES["報告書"] = {"body": original["body"], "slots": original["slots"] + ("Memo",)}
        try:
            self.assertIn("報告書", template_search.search_templates("memo"))
            self.assertIn("報告書", template_search.search_templates("MEMO"))
        finally:
            templates.TEMPLATES["報告書"] = original

    # 一致が無い時は空のリストになることを確かめる
    def test_search_no_match_is_empty(self):
        self.assertEqual(template_search.search_templates("存在しない語"), [])

    # 空の検索語は、全てのひな形に一致することを確かめる
    def test_search_empty_query_matches_all(self):
        self.assertEqual(template_search.search_templates(""), list(templates.TEMPLATES.keys()))

    # 検索語が文字列でない時は ValueError になることを確かめる
    def test_search_non_string_rejected(self):
        for bad in (None, 1, ["お礼"]):
            with self.assertRaises(ValueError):
                template_search.search_templates(bad)

    # --- U4136 埋める語の一覧 ---

    # 埋める語が本文に現れる順に返ることを確かめる
    def test_required_slots_in_body_order(self):
        self.assertEqual(
            template_search.required_slots("報告書"),
            ["件名", "提出先", "提出者", "概要", "結果"],
        )

    # 本文で同じ語が二度現れても、一覧には一度だけ入ることを確かめる
    def test_required_slots_deduplicated(self):
        original = templates.TEMPLATES["思い出の文"]
        templates.TEMPLATES["思い出の文"] = {"body": "{題名} {題名} {場面}", "slots": ("題名", "場面")}
        try:
            self.assertEqual(template_search.required_slots("思い出の文"), ["題名", "場面"])
        finally:
            templates.TEMPLATES["思い出の文"] = original

    # 語を持つ全てのひな形で、一覧の語の集合が本文の語と一致することを確かめる
    def test_required_slots_match_declared_slots(self):
        for name, item in templates.TEMPLATES.items():
            with self.subTest(name=name):
                self.assertEqual(set(template_search.required_slots(name)), set(item["slots"]))

    # 語の無いひな形では空のリストになることを確かめる（本文に語が無い場合の境界）
    def test_required_slots_empty_when_no_slot(self):
        original = templates.TEMPLATES["思い出の文"]
        templates.TEMPLATES["思い出の文"] = {"body": "語の無い本文", "slots": ()}
        try:
            self.assertEqual(template_search.required_slots("思い出の文"), [])
        finally:
            templates.TEMPLATES["思い出の文"] = original

    # 未知の名前と文字列でない名前は ValueError になることを確かめる
    def test_required_slots_unknown_name_rejected(self):
        for bad in ("存在しない", None, 3):
            with self.assertRaises(ValueError):
                template_search.required_slots(bad)


if __name__ == "__main__":
    unittest.main()
