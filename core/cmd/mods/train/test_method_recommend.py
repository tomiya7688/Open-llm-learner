"""method_recommend モジュールの単体試験です。"""

import unittest

from method_recommend import RULES, recommend

PURPOSES = ["翻訳", "校正", "要約", "チャット", "検索", "分類"]


class RulesTest(unittest.TestCase):
    # 必須の目的がすべて規則に含まれる
    def test_all_required_purposes_are_present(self):
        present = {rule["purpose"] for rule in RULES}
        for purpose in PURPOSES:
            self.assertIn(purpose, present)

    # 各目的には少なくとも 2 つの手法がある
    def test_each_purpose_has_at_least_two_methods(self):
        for purpose in PURPOSES:
            count = sum(1 for rule in RULES if rule["purpose"] == purpose)
            self.assertGreaterEqual(count, 2, purpose)

    # 各規則は必要な 4 つの項目を持つ
    def test_each_rule_has_required_fields(self):
        for rule in RULES:
            self.assertEqual(set(rule), {"purpose", "needs_vram_mb", "method", "reason"})
            self.assertIsInstance(rule["needs_vram_mb"], int)
            self.assertGreaterEqual(rule["needs_vram_mb"], 0)


class RecommendTest(unittest.TestCase):
    # 返り値は method・reason・fits の 3 項目を持つ辞書のリストである
    def test_result_items_have_method_reason_fits(self):
        result = recommend("翻訳", 0, 0)
        self.assertTrue(result)
        for item in result:
            self.assertEqual(set(item), {"method", "reason", "fits"})
            self.assertIsInstance(item["fits"], bool)

    # 資源が 0 でも、VRAM 不要の手法は収まる
    def test_zero_vram_fits_zero_cost_methods(self):
        result = recommend("校正", 0, 0)
        fitting = [item for item in result if item["fits"]]
        self.assertTrue(fitting)
        self.assertTrue(all(item["fits"] for item in result[: len(fitting)]))

    # 収まる手法が先に並び、収まらない手法が後に続く
    def test_fitting_methods_come_first(self):
        result = recommend("要約", 4000, 0)
        flags = [item["fits"] for item in result]
        self.assertEqual(flags, sorted(flags, reverse=True))

    # 同じ収まり方の中では、必要 VRAM の少ない順に並ぶ
    def test_ascending_vram_within_fit_group(self):
        result = recommend("要約", 100000, 0)
        needs = {rule["method"]: rule["needs_vram_mb"] for rule in RULES}
        values = [needs[item["method"]] for item in result]
        self.assertEqual(values, sorted(values))

    # VRAM が足りない時は大型の手法が収まらないと判定される
    def test_large_method_does_not_fit_small_vram(self):
        result = recommend("翻訳", 1000, 0)
        large = [item for item in result if item["method"] == "大型 LLM による翻訳"]
        self.assertEqual(len(large), 1)
        self.assertFalse(large[0]["fits"])

    # 必要 VRAM と同じ量なら収まると判定される（境界値）
    def test_exact_vram_boundary_fits(self):
        result = recommend("分類", 2048, 0)
        small = [item for item in result if item["method"] == "小型 Transformer 分類モデル"]
        self.assertTrue(small[0]["fits"])

    # 1 MB 足りないだけで収まらないと判定される（境界値）
    def test_one_mb_short_does_not_fit(self):
        result = recommend("分類", 2047, 0)
        small = [item for item in result if item["method"] == "小型 Transformer 分類モデル"]
        self.assertFalse(small[0]["fits"])

    # RAM が 0 でも有効な値なので推薦は成立する
    def test_zero_ram_is_accepted(self):
        result = recommend("検索", 0, 0)
        self.assertTrue(result)

    # 返り値の候補数は、その目的の規則数と一致する
    def test_candidate_count_matches_rules(self):
        for purpose in PURPOSES:
            expected = sum(1 for rule in RULES if rule["purpose"] == purpose)
            self.assertEqual(len(recommend(purpose, 0, 0)), expected, purpose)

    # 理由は空でない日本語の文字列である
    def test_reason_is_non_empty_text(self):
        for item in recommend("チャット", 8192, 0):
            self.assertTrue(item["reason"])

    # 未知の目的は ValueError になり、メッセージは日本語である
    def test_unknown_purpose_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            recommend("未知の目的", 0, 0)
        self.assertIn("未対応", str(ctx.exception))

    # 目的が文字列でなければ TypeError になる
    def test_non_string_purpose_raises_type_error(self):
        with self.assertRaises(TypeError):
            recommend(None, 0, 0)

    # VRAM が負なら ValueError になる
    def test_negative_vram_raises_value_error(self):
        with self.assertRaises(ValueError):
            recommend("翻訳", -1, 0)

    # RAM が負なら ValueError になる
    def test_negative_ram_raises_value_error(self):
        with self.assertRaises(ValueError):
            recommend("翻訳", 0, -1)

    # bool の値は整数として扱わず TypeError になる
    def test_bool_vram_is_rejected(self):
        with self.assertRaises(TypeError):
            recommend("翻訳", True, 0)

    # 浮動小数点の資源量は TypeError になる
    def test_float_ram_is_rejected(self):
        with self.assertRaises(TypeError):
            recommend("翻訳", 0, 1.5)

    # 入力を変更せず、同じ引数で同じ結果を返す（純粋な関数）
    def test_same_input_gives_same_output(self):
        first = recommend("要約", 4000, 100)
        second = recommend("要約", 4000, 100)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
