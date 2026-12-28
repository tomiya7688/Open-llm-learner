# 利用の傾向の集計（usage_profile.profile）の試験（Issue #85）。
import copy
import unittest

import usage_profile


class TestUsageProfile(unittest.TestCase):
    # 基本の集計で、合計・回数・割合・上位が正しいことを確かめる
    def test_basic_counts_shares_and_top(self):
        result = usage_profile.profile(
            [{"use": "chat", "count": 3}, {"use": "summary", "count": 1}],
            top=1,
        )
        self.assertEqual(result["total"], 4)
        self.assertEqual(result["counts"], {"chat": 3, "summary": 1})
        self.assertEqual(result["shares"], {"chat": 0.75, "summary": 0.25})
        self.assertEqual(result["top"], ["chat"])

    # 同じ use の記録は回数を足して一つにまとめる
    def test_duplicate_uses_are_merged(self):
        result = usage_profile.profile(
            [
                {"use": "chat", "count": 2},
                {"use": "chat", "count": 5},
                {"use": "code", "count": 1},
            ]
        )
        self.assertEqual(result["counts"], {"chat": 7, "code": 1})
        self.assertEqual(result["total"], 8)

    # 合計が 0 の時は割り算せず、割合を 0.0 にする
    def test_zero_total_gives_zero_shares(self):
        result = usage_profile.profile([{"use": "chat", "count": 0}, {"use": "code", "count": 0}])
        self.assertEqual(result["total"], 0)
        self.assertEqual(result["shares"], {"chat": 0.0, "code": 0.0})

    # 記録が空の時は、合計 0・空の回数・空の上位になる
    def test_empty_records(self):
        result = usage_profile.profile([])
        self.assertEqual(result, {"total": 0, "counts": {}, "shares": {}, "top": []})

    # top を省略した時は既定値の 3 件まで返す
    def test_default_top_is_three(self):
        records = [{"use": name, "count": 10 - i} for i, name in enumerate(["a", "b", "c", "d", "e"])]
        result = usage_profile.profile(records)
        self.assertEqual(result["top"], ["a", "b", "c"])

    # 回数が同じ時は use の名前の順に並べる
    def test_ties_are_sorted_by_name(self):
        records = [{"use": "zeta", "count": 2}, {"use": "alpha", "count": 2}, {"use": "mid", "count": 5}]
        result = usage_profile.profile(records, top=3)
        self.assertEqual(result["top"], ["mid", "alpha", "zeta"])

    # top が件数より大きい時は、ある分だけ返す
    def test_top_larger_than_count_returns_all(self):
        result = usage_profile.profile([{"use": "chat", "count": 1}], top=10)
        self.assertEqual(result["top"], ["chat"])

    # 割合は小数点以下 4 桁に丸める
    def test_shares_are_rounded_to_four_digits(self):
        result = usage_profile.profile([{"use": "a", "count": 1}, {"use": "b", "count": 2}])
        self.assertEqual(result["shares"], {"a": 0.3333, "b": 0.6667})

    # 引数の records は書き換えない
    def test_input_is_not_mutated(self):
        records = [{"use": "chat", "count": 1}, {"use": "chat", "count": 2}]
        before = copy.deepcopy(records)
        usage_profile.profile(records)
        self.assertEqual(records, before)

    # top が 0 の時は ValueError
    def test_top_zero_raises(self):
        with self.assertRaises(ValueError):
            usage_profile.profile([], top=0)

    # top が bool の時は ValueError（True を 1 とみなさない）
    def test_top_bool_raises(self):
        with self.assertRaises(ValueError):
            usage_profile.profile([], top=True)

    # top が文字列の時は ValueError
    def test_top_string_raises(self):
        with self.assertRaises(ValueError):
            usage_profile.profile([], top="3")

    # records が列でない時は ValueError
    def test_records_not_list_raises(self):
        with self.assertRaises(ValueError):
            usage_profile.profile({"use": "chat", "count": 1})

    # 記録が辞書でない時は ValueError
    def test_record_not_dict_raises(self):
        with self.assertRaises(ValueError):
            usage_profile.profile(["chat"])

    # use と count 以外の項目を持つ記録は ValueError（個人情報を入れない）
    def test_extra_key_raises(self):
        with self.assertRaises(ValueError):
            usage_profile.profile([{"use": "chat", "count": 1, "user": "someone"}])

    # use が空、または空白だけの時は ValueError
    def test_empty_use_raises(self):
        with self.assertRaises(ValueError):
            usage_profile.profile([{"use": "", "count": 1}])
        with self.assertRaises(ValueError):
            usage_profile.profile([{"use": "   ", "count": 1}])

    # count が bool の時は ValueError
    def test_count_bool_raises(self):
        with self.assertRaises(ValueError):
            usage_profile.profile([{"use": "chat", "count": True}])

    # count が負の時は ValueError
    def test_negative_count_raises(self):
        with self.assertRaises(ValueError):
            usage_profile.profile([{"use": "chat", "count": -1}])

    # count が小数の時は ValueError
    def test_float_count_raises(self):
        with self.assertRaises(ValueError):
            usage_profile.profile([{"use": "chat", "count": 1.5}])


if __name__ == "__main__":
    unittest.main()
