# 歩留まりと生産量の集計（yield_rate.py）の試験（U3607）。歩留まり・合計・一日の平均と、入力の拒否の条件を確かめる。
import unittest

import yield_rate


# {"責務":{"YieldSummaryTest":"歩留まりの計算と丸め、合計と一日の平均、入力の拒否を確かめる"}}
class YieldSummaryTest(unittest.TestCase):

    # {"責務":{"test_basic":"投入 200・産出 150 の一行で、歩留まり 75.0％ と合計・平均が出ることを確かめる"}}
    def test_basic(self):
        out = yield_rate.yield_summary([(200, 150)])
        self.assertEqual(out["yield_percent"], 75.0)
        self.assertEqual(out["total_input"], 200.0)
        self.assertEqual(out["total_output"], 150.0)
        self.assertEqual(out["daily_average"], 150.0)

    # {"責務":{"test_multiple_days":"複数行の合計から歩留まりを出し、一日の平均を行数で割ることを確かめる"}}
    def test_multiple_days(self):
        out = yield_rate.yield_summary([(100, 90), (100, 80), (200, 130)])
        self.assertEqual(out["total_input"], 400.0)
        self.assertEqual(out["total_output"], 300.0)
        self.assertEqual(out["yield_percent"], 75.0)
        self.assertEqual(out["daily_average"], 100.0)

    # {"責務":{"test_round_to_one_decimal":"歩留まりが小数第1位に四捨五入されることを確かめる"}}
    def test_round_to_one_decimal(self):
        # 2 ÷ 3 × 100 = 66.666… → 66.7
        self.assertEqual(yield_rate.yield_summary([(3, 2)])["yield_percent"], 66.7)
        # 1 ÷ 8 × 100 = 12.5 → 小数第1位で 12.5 のまま
        self.assertEqual(yield_rate.yield_summary([(8, 1)])["yield_percent"], 12.5)

    # {"責務":{"test_half_rounds_up":"小数第2位がちょうど 5 の時、切り上がる（ROUND_HALF_UP）ことを確かめる"}}
    def test_half_rounds_up(self):
        # 1 ÷ 16 × 100 = 6.25 → 6.3
        self.assertEqual(yield_rate.yield_summary([(16, 1)])["yield_percent"], 6.3)

    # {"責務":{"test_zero_output_allowed":"産出量 0 は有効で、歩留まり 0.0％ になることを確かめる"}}
    def test_zero_output_allowed(self):
        out = yield_rate.yield_summary([(50, 0)])
        self.assertEqual(out["yield_percent"], 0.0)
        self.assertEqual(out["daily_average"], 0.0)

    # {"責務":{"test_float_inputs":"小数の数も受け付けることを確かめる"}}
    def test_float_inputs(self):
        out = yield_rate.yield_summary([(10.5, 5.25)])
        self.assertEqual(out["yield_percent"], 50.0)

    # {"責務":{"test_input_not_modified":"引数の list を書き換えないことを確かめる"}}
    def test_input_not_modified(self):
        items = [[10, 5]]
        yield_rate.yield_summary(items)
        self.assertEqual(items, [[10, 5]])

    # {"責務":{"test_empty_rejected":"空の列を ValueError で拒否することを確かめる"}}
    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            yield_rate.yield_summary([])

    # {"責務":{"test_zero_or_negative_input_rejected":"投入量が 0 以下の行を ValueError で拒否することを確かめる"}}
    def test_zero_or_negative_input_rejected(self):
        for inp in [0, -1, -0.5]:
            with self.subTest(inp=inp):
                with self.assertRaises(ValueError):
                    yield_rate.yield_summary([(10, 5), (inp, 1)])

    # {"責務":{"test_negative_output_rejected":"産出量が負の行を ValueError で拒否することを確かめる"}}
    def test_negative_output_rejected(self):
        with self.assertRaises(ValueError):
            yield_rate.yield_summary([(10, -1)])

    # {"責務":{"test_bad_row_shape_rejected":"行が二要素の組でない時を ValueError で拒否することを確かめる"}}
    def test_bad_row_shape_rejected(self):
        for bad in [(10,), (10, 5, 1), 10, "ab"]:
            with self.subTest(row=bad):
                with self.assertRaises(ValueError):
                    yield_rate.yield_summary([bad])

    # {"責務":{"test_non_finite_rejected":"NaN と無限大を ValueError で拒否することを確かめる"}}
    def test_non_finite_rejected(self):
        for bad in [float("nan"), float("inf")]:
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    yield_rate.yield_summary([(bad, 1)])
                with self.assertRaises(ValueError):
                    yield_rate.yield_summary([(10, bad)])

    # {"責務":{"test_bool_and_string_rejected":"bool と文字列の数を TypeError で拒否することを確かめる"}}
    def test_bool_and_string_rejected(self):
        with self.assertRaises(TypeError):
            yield_rate.yield_summary([(True, 1)])
        with self.assertRaises(TypeError):
            yield_rate.yield_summary([(10, "5")])


if __name__ == "__main__":
    unittest.main()
