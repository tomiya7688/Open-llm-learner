# 操作の一覧（action_catalog）の試験。固定データの条件、検索、分類ごとの集計、組み合わせ判定、型の誤りの拒否を確かめる（Issue #92）。
# {"責務":"action_catalog の四つの関数と CATALOG の条件を標準ライブラリの unittest で確かめる",
#  "処理":["CATALOG の件数と分類の条件を確かめる","search の一致、順序、大文字小文字、空と型の誤りを確かめる","by_category と combine の結果を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
import copy
import unittest

import action_catalog


class ActionCatalogDataTest(unittest.TestCase):
    # {"責務":"CATALOG の固定データの条件を確かめる","処理":["件数と分類の数を確かめる","id が重複しないことを確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_has_at_least_twelve_entries(self):
        # 最低十二件あることを確かめる
        self.assertGreaterEqual(len(action_catalog.CATALOG), 12)

    def test_each_required_category_has_two_or_more(self):
        # 六つの分類それぞれに二件以上あることを確かめる
        groups = action_catalog.by_category(action_catalog.CATALOG)
        for name in ("翻訳", "校正", "要約", "チャット", "検索", "分類"):
            self.assertIn(name, groups)
            self.assertGreaterEqual(len(groups[name]), 2)

    def test_ids_are_unique(self):
        # id が重複しないことを確かめる
        ids = [item["id"] for item in action_catalog.CATALOG]
        self.assertEqual(len(ids), len(set(ids)))


class SearchTest(unittest.TestCase):
    # {"責務":"search の一致と誤りの拒否を確かめる","処理":["title と keywords の一致を確かめる","空や型の誤りを確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_search_matches_title(self):
        # title の語で見つかることを確かめる
        self.assertEqual(action_catalog.search(action_catalog.CATALOG, "英語を日本語"), ["tr_en_ja"])

    def test_search_matches_keyword(self):
        # keywords の語で見つかることを確かめる
        self.assertEqual(
            action_catalog.search(action_catalog.CATALOG, "感情"),
            ["cls_emotion"],
        )

    def test_search_is_case_insensitive(self):
        # 大文字小文字を区別しないことを確かめる
        self.assertEqual(action_catalog.search(action_catalog.CATALOG, "HELP"), ["search_help"])

    def test_search_keeps_catalog_order(self):
        # 一致の結果が一覧の順であることを確かめる
        found = action_catalog.search(action_catalog.CATALOG, "要約")
        self.assertEqual(found, ["sum_short", "sum_points"])

    def test_search_no_match_returns_empty_list(self):
        # 一致が無い時は空の list を返すことを確かめる
        self.assertEqual(action_catalog.search(action_catalog.CATALOG, "存在しない語"), [])

    def test_search_empty_text_raises_japanese_value_error(self):
        # 空の検索語は日本語の ValueError になることを確かめる
        with self.assertRaises(ValueError) as ctx:
            action_catalog.search(action_catalog.CATALOG, "   ")
        self.assertIn("検索語", str(ctx.exception))

    def test_search_non_string_text_raises_value_error(self):
        # 文字列でない検索語は ValueError になることを確かめる
        with self.assertRaises(ValueError):
            action_catalog.search(action_catalog.CATALOG, 1)


class ByCategoryAndCombineTest(unittest.TestCase):
    # {"責務":"by_category と combine の結果を確かめる","処理":["分類ごとの id の list を確かめる","組み合わせの ok と理由、不明な id、型の誤りを確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_by_category_groups_ids(self):
        # 分類ごとに id が集まることを確かめる
        groups = action_catalog.by_category(action_catalog.CATALOG)
        self.assertEqual(groups["校正"], ["proof_typo", "proof_polite"])

    def test_combine_different_categories_is_ok(self):
        # 異なる分類の組み合わせは ok になることを確かめる
        result = action_catalog.combine("tr_ja_en", "sum_short", action_catalog.CATALOG)
        self.assertTrue(result["ok"])
        self.assertIsInstance(result["reason"], str)

    def test_combine_same_category_is_not_ok(self):
        # 同じ分類の組み合わせは ok にならないことを確かめる
        result = action_catalog.combine("tr_ja_en", "tr_en_ja", action_catalog.CATALOG)
        self.assertFalse(result["ok"])

    def test_combine_unknown_id_is_not_ok(self):
        # 存在しない id は ok が False になることを確かめる
        result = action_catalog.combine("tr_ja_en", "no_such_id", action_catalog.CATALOG)
        self.assertFalse(result["ok"])
        self.assertIn("no_such_id", result["reason"])

    def test_combine_bad_type_raises_value_error(self):
        # id が文字列でなければ ValueError になることを確かめる
        with self.assertRaises(ValueError):
            action_catalog.combine(None, "sum_short", action_catalog.CATALOG)

    def test_bad_catalog_raises_value_error(self):
        # 一覧の形が違えば ValueError になることを確かめる
        with self.assertRaises(ValueError):
            action_catalog.by_category("not a list")
        with self.assertRaises(ValueError):
            action_catalog.search([{"id": "x"}], "x")

    def test_catalog_is_not_changed_by_calls(self):
        # 関数の呼び出しで CATALOG が変わらないことを確かめる
        before = copy.deepcopy(action_catalog.CATALOG)
        action_catalog.search(action_catalog.CATALOG, "翻訳")
        action_catalog.combine("tr_ja_en", "sum_short", action_catalog.CATALOG)
        self.assertEqual(before, action_catalog.CATALOG)


if __name__ == "__main__":
    unittest.main()
