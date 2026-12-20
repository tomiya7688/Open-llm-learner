"""evacuation_plan_op の単体試験（K01）。"""

import unittest

from evacuation_plan_op import format_evacuation_summary, utility_evacuation_plan_op


# 世代の例（step が小さいほど古い）
GENS = [
    {"name": "g1", "step": 1, "bytes": 1000},
    {"name": "g2", "step": 2, "bytes": 2000},
    {"name": "g3", "step": 3, "bytes": 1024},
]


class UtilityEvacuationPlanOpTest(unittest.TestCase):
    # 正常: 古い順に移す対象を items に入れ、合計バイトを返す。
    def test_returns_items_and_total_bytes(self):
        result = utility_evacuation_plan_op({"generations": GENS, "free_bytes": 0, "need_bytes": 2500})
        self.assertEqual(
            result,
            {"items": [{"name": "g1", "bytes": 1000}, {"name": "g2", "bytes": 2000}], "total_bytes": 3000},
        )

    # 既に足りる: 対象は空で、合計は 0。
    def test_empty_when_space_already_enough(self):
        result = utility_evacuation_plan_op({"generations": GENS, "free_bytes": 5000, "need_bytes": 100})
        self.assertEqual(result, {"items": [], "total_bytes": 0})

    # 最新保護: 最新 1 件は移さず、足りなくても残す。
    def test_latest_generation_is_kept(self):
        result = utility_evacuation_plan_op({"generations": GENS, "free_bytes": 0, "need_bytes": 10**9})
        names = [item["name"] for item in result["items"]]
        self.assertNotIn("g3", names)
        self.assertEqual(names, ["g1", "g2"])

    # 空の世代一覧: 対象は空。
    def test_empty_generations(self):
        result = utility_evacuation_plan_op({"generations": [], "free_bytes": 0, "need_bytes": 1})
        self.assertEqual(result, {"items": [], "total_bytes": 0})

    # 不正: params が dict でない時は ValueError。
    def test_non_dict_params_raises(self):
        with self.assertRaises(ValueError):
            utility_evacuation_plan_op([1, 2, 3])

    # 不正: 必要な項目が欠けていれば ValueError。
    def test_missing_key_raises(self):
        with self.assertRaises(ValueError):
            utility_evacuation_plan_op({"generations": GENS, "free_bytes": 0})

    # 不正: plan_evacuation の検査（負の空きなど）がそのまま ValueError になる。
    def test_invalid_value_raises(self):
        with self.assertRaises(ValueError):
            utility_evacuation_plan_op({"generations": GENS, "free_bytes": -1, "need_bytes": 0})

    # 不正: name の重複は ValueError。
    def test_duplicate_name_raises(self):
        dup = [{"name": "a", "step": 1, "bytes": 1}, {"name": "a", "step": 2, "bytes": 1}]
        with self.assertRaises(ValueError):
            utility_evacuation_plan_op({"generations": dup, "free_bytes": 0, "need_bytes": 1})


class FormatEvacuationSummaryTest(unittest.TestCase):
    # 正常: 件数と合計バイトを日本語の1行にする。
    def test_formats_count_and_total(self):
        text = format_evacuation_summary({"items": [{"name": "g1", "bytes": 1}, {"name": "g2", "bytes": 2}], "total_bytes": 3072})
        self.assertEqual(text, "退避対象は 2 件、合計 3072 バイトです。")

    # 正常: 対象が無ければ 0 件・0 バイトと表示する。
    def test_formats_empty(self):
        self.assertEqual(format_evacuation_summary({"items": [], "total_bytes": 0}), "退避対象は 0 件、合計 0 バイトです。")

    # 表示は1行である（改行を含まない）。
    def test_single_line(self):
        text = format_evacuation_summary({"items": [], "total_bytes": 0})
        self.assertNotIn("\n", text)

    # 不正: dict でない・項目が欠けている・型が違う時は ValueError。
    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            format_evacuation_summary([])
        with self.assertRaises(ValueError):
            format_evacuation_summary({"items": []})
        with self.assertRaises(ValueError):
            format_evacuation_summary({"items": {}, "total_bytes": 0})
        with self.assertRaises(ValueError):
            format_evacuation_summary({"items": [], "total_bytes": True})


if __name__ == "__main__":
    unittest.main()
