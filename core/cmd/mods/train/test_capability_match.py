"""capability_match の宣言の作成と照合・候補の並べ替えを確かめる試験です。"""

import unittest

import capability_match as cm


class CapabilityMatchTest(unittest.TestCase):
    # {"責務":"capability_match の各関数の正しい動作と誤った入力の拒否を確かめる","処理":["名前の一覧・宣言の作成・照合・候補の並べ替えを検査する","誤った型・名前・水準を ValueError で拒否することを検査する"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"失敗時は unittest の失敗","補足":"モデルの読み込みや実行は行わない"}

    def test_names_are_at_least_eight(self):
        # 固定の能力名が 8 個以上あることを確かめる
        self.assertGreaterEqual(len(cm.CAPABILITY_NAMES), 8)

    def test_make_record_returns_copy(self):
        # 宣言が model と複製した capabilities を持つことを確かめる
        caps = {"翻訳": 3}
        record = cm.make_record("m1", caps)
        self.assertEqual(record, {"model": "m1", "capabilities": {"翻訳": 3}})
        caps["翻訳"] = 5
        self.assertEqual(record["capabilities"]["翻訳"], 3)

    def test_unknown_name_is_rejected(self):
        # 一覧にない能力の名前が ValueError になることを確かめる
        with self.assertRaises(ValueError):
            cm.make_record("m1", {"未知": 1})

    def test_level_out_of_range_is_rejected(self):
        # 水準が 0〜5 の外なら ValueError になることを確かめる
        with self.assertRaises(ValueError):
            cm.make_record("m1", {"翻訳": 6})
        with self.assertRaises(ValueError):
            cm.make_record("m1", {"翻訳": -1})

    def test_bool_level_is_rejected(self):
        # bool は整数として受け付けないことを確かめる
        with self.assertRaises(ValueError):
            cm.make_record("m1", {"翻訳": True})

    def test_non_str_model_is_rejected(self):
        # モデルの名前が文字列でなければ ValueError になることを確かめる
        with self.assertRaises(ValueError):
            cm.make_record(1, {"翻訳": 1})

    def test_non_dict_capabilities_is_rejected(self):
        # 能力が辞書でなければ ValueError になることを確かめる
        with self.assertRaises(ValueError):
            cm.make_record("m1", ["翻訳"])

    def test_match_ok_when_all_levels_met(self):
        # 必要な水準を満たす時 ok が True で missing が空になることを確かめる
        record = cm.make_record("m1", {"翻訳": 3, "要約": 2})
        self.assertEqual(cm.match(record, {"翻訳": 2}), {"ok": True, "missing": []})

    def test_match_lists_missing_sorted_by_name(self):
        # 不足している能力が名前の昇順に並ぶことを確かめる
        record = cm.make_record("m1", {"翻訳": 1})
        result = cm.match(record, {"要約": 2, "チャット": 4, "翻訳": 3})
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["missing"],
            [
                {"name": "チャット", "have": 0, "need": 4},
                {"name": "翻訳", "have": 1, "need": 3},
                {"name": "要約", "have": 0, "need": 2},
            ],
        )

    def test_match_empty_required_is_ok(self):
        # 要求が空なら常に満たすことを確かめる
        record = cm.make_record("m1", {})
        self.assertEqual(cm.match(record, {}), {"ok": True, "missing": []})

    def test_match_rejects_bad_record(self):
        # record に model や capabilities がなければ ValueError になることを確かめる
        with self.assertRaises(ValueError):
            cm.match({"model": "m1"}, {})

    def test_best_models_filters_and_orders_by_sum(self):
        # 合計の多い順に並ぶことを確かめる
        records = [
            {"model": "a", "capabilities": {"翻訳": 2}},
            {"model": "b", "capabilities": {"翻訳": 4, "要約": 1}},
            {"model": "c", "capabilities": {"要約": 5}},
        ]
        self.assertEqual(cm.best_models(records, {"翻訳": 2}), ["b", "a"])

    def test_best_models_ties_ordered_by_name(self):
        # 合計が同じ時は名前の昇順に並ぶことを確かめる
        records = [
            {"model": "z", "capabilities": {"翻訳": 3}},
            {"model": "y", "capabilities": {"翻訳": 3}},
        ]
        self.assertEqual(cm.best_models(records, {"翻訳": 1}), ["y", "z"])

    def test_best_models_none_satisfy(self):
        # 要求を満たすものがなければ空の一覧になることを確かめる
        records = [{"model": "a", "capabilities": {"翻訳": 1}}]
        self.assertEqual(cm.best_models(records, {"翻訳": 5}), [])

    def test_best_models_rejects_non_list(self):
        # records が一覧でなければ ValueError になることを確かめる
        with self.assertRaises(ValueError):
            cm.best_models({"model": "a"}, {})

    def test_best_models_rejects_bad_required(self):
        # 要求の水準が誤れば ValueError になることを確かめる
        with self.assertRaises(ValueError):
            cm.best_models([], {"翻訳": 9})

    def test_capability_names_are_strings_unique(self):
        # 能力の名前が文字列で重複しないことを確かめる
        self.assertTrue(all(isinstance(n, str) for n in cm.CAPABILITY_NAMES))
        self.assertEqual(len(set(cm.CAPABILITY_NAMES)), len(cm.CAPABILITY_NAMES))

    def test_match_does_not_mutate_required(self):
        # 照合が要求の辞書を変えないことを確かめる
        record = cm.make_record("m1", {"翻訳": 1})
        required = {"翻訳": 2}
        cm.match(record, required)
        self.assertEqual(required, {"翻訳": 2})


if __name__ == "__main__":
    unittest.main()
