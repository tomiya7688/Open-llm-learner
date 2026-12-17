# neo_plan_diff の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_plan_diff import diff_plans


# {"責務":{"DiffPlansTest":"diff_plans の差の検出、片方だけの鍵、並び順、不正・空の入力を確かめる"},
#  "処理":["同じ計画の差が空になることを確かめる","値・片方だけの鍵・None と無い鍵の違いを確かめる","鍵の並び順と不正な型を確かめる"]}
class DiffPlansTest(unittest.TestCase):
    # 正常: 同じ内容なら差は空の一覧
    def test_same_plans_have_no_difference(self):
        self.assertEqual(diff_plans({"a": 1, "b": "x"}, {"a": 1, "b": "x"}), [])

    # 正常: 値が違う鍵は before と after の両方を入れる
    def test_changed_value_is_reported(self):
        result = diff_plans({"tier": "cpu_only"}, {"tier": "gpu_low"})
        self.assertEqual(result, [{"key": "tier", "before": "cpu_only", "after": "gpu_low"}])

    # 正常: 片方にしか無い鍵は、無い側を None にして差に入れる
    def test_key_only_on_one_side_is_reported(self):
        result = diff_plans({"a": 1}, {"b": 2})
        self.assertEqual(result, [
            {"key": "a", "before": 1, "after": None},
            {"key": "b", "before": None, "after": 2},
        ])

    # 正常: 値が None の鍵と、鍵が無いことは区別して差に入れる
    def test_none_value_differs_from_missing_key(self):
        result = diff_plans({"a": None}, {})
        self.assertEqual(result, [{"key": "a", "before": None, "after": None}])

    # 正常: 差の一覧は鍵の順に並ぶ
    def test_result_is_sorted_by_key(self):
        result = diff_plans({"c": 1, "a": 1}, {"c": 2, "a": 2, "b": 3})
        self.assertEqual([item["key"] for item in result], ["a", "b", "c"])

    # 空: 両方とも空の辞書なら差は空
    def test_empty_plans_have_no_difference(self):
        self.assertEqual(diff_plans({}, {}), [])

    # 空: 片方だけ空なら、もう片方の全ての鍵が差になる
    def test_one_empty_side_reports_all_keys(self):
        result = diff_plans({}, {"a": 1})
        self.assertEqual(result, [{"key": "a", "before": None, "after": 1}])

    # 不正: before が辞書でなければ TypeError
    def test_non_dict_before_raises_type_error(self):
        with self.assertRaises(TypeError):
            diff_plans([("a", 1)], {})

    # 不正: after が辞書でなければ TypeError
    def test_non_dict_after_raises_type_error(self):
        with self.assertRaises(TypeError):
            diff_plans({}, None)

    # 不正: 並べられない鍵の型が混ざれば TypeError
    def test_mixed_key_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            diff_plans({"a": 1}, {1: 2})


if __name__ == "__main__":
    unittest.main()
