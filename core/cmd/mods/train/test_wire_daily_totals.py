#!/usr/bin/env python3
# wire_daily_totals の run と OP_NAME を検証する unittest。外部接続・ファイル入出力はない。
import copy
import unittest

import wire_daily_totals


class WireDailyTotalsTest(unittest.TestCase):
    # wire_daily_totals の振る舞いを確かめるテストケース

    def test_op_name(self):
        # OP_NAME の値が規定どおりか確かめる
        self.assertEqual(wire_daily_totals.OP_NAME, "utility_daily_totals_op")

    def test_normal_call_returns_totals(self):
        # 正しい行を渡すと totals キーを持つ dict が返り、同じ日付は合計される
        params = {"rows": [("2026-01-02", 1.5), ("2026-01-01", 2), ("2026-01-02", 0.5)]}
        result = wire_daily_totals.run(params)
        self.assertIsInstance(result, dict)
        self.assertIn("totals", result)
        self.assertEqual(result["totals"], [("2026-01-01", 2.0), ("2026-01-02", 2.0)])

    def test_non_dict_raises_type_error(self):
        # dict でない入力は TypeError になる
        with self.assertRaises(TypeError):
            wire_daily_totals.run([("2026-01-01", 1)])

    def test_missing_rows_raises_value_error(self):
        # rows キーが無いと ValueError になる
        with self.assertRaises(ValueError):
            wire_daily_totals.run({"other": 1})

    def test_input_not_mutated(self):
        # 入力 dict と行の列は呼び出し後も変わらない
        params = {"rows": [["2026-03-05", 3], ("2026-03-04", 1.25)]}
        before = copy.deepcopy(params)
        wire_daily_totals.run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
