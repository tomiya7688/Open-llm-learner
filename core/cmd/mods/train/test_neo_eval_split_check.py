import unittest

from neo_eval_split_check import neo_eval_split_check


class NeoEvalSplitCheckTest(unittest.TestCase):
    # 正常系: 範囲内の割合は ok になり、百分率の文字列が付くことを確認する

    def test_typical_ratio_shows_percent(self):
        self.assertEqual(
            neo_eval_split_check(0.1), {"ok": True, "problems": [], "percent": "10%"}
        )

    def test_one_decimal_percent_is_kept(self):
        self.assertEqual(neo_eval_split_check(0.125)["percent"], "12.5%")

    def test_extra_decimals_are_rounded_to_one_decimal(self):
        # 0.1234 は 12.34 → 12.3 になる（小数第2位以下は四捨五入する）
        self.assertEqual(neo_eval_split_check(0.1234)["percent"], "12.3%")

    # 境界値: 下限 0.01 と上限 0.5 は有効、そのわずか外は無効であることを確認する

    def test_accepts_both_bounds(self):
        self.assertEqual(neo_eval_split_check(0.01)["percent"], "1%")
        self.assertEqual(neo_eval_split_check(0.5)["percent"], "50%")

    def test_rejects_just_outside_bounds_with_empty_percent(self):
        for value in (0.009, 0.5001):
            result = neo_eval_split_check(value)
            self.assertFalse(result["ok"])
            self.assertEqual(result["percent"], "")
            self.assertEqual(len(result["problems"]), 1)

    # 値の問題: NaN は problems に入り、例外にはならないことを確認する

    def test_nan_becomes_problem(self):
        result = neo_eval_split_check(float("nan"))
        self.assertFalse(result["ok"])
        self.assertEqual(result["percent"], "")

    # 型エラー: bool と文字列は TypeError になることを確認する

    def test_bool_and_string_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_eval_split_check(True)
        with self.assertRaises(TypeError):
            neo_eval_split_check("0.1")


if __name__ == "__main__":
    unittest.main()
