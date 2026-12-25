"""resource_contract の単体試験です。

正常系・異常系と境界値（精度が下限と同じ値の時は許容）を確認します。
"""

import math
import unittest

import resource_contract_budget as rc


class MakeContractTest(unittest.TestCase):
    # 正常な値では 3 項目を float の辞書として返すことを確認する
    def test_returns_float_dict(self):
        contract = rc.make_contract(10, 2, 0.5)
        self.assertEqual(
            contract,
            {"max_seconds": 10.0, "max_memory_gb": 2.0, "min_accuracy": 0.5},
        )
        self.assertIsInstance(contract["max_seconds"], float)

    # 精度の境界（0 と 1）は許容されることを確認する
    def test_accuracy_bounds_allowed(self):
        self.assertEqual(rc.make_contract(1, 1, 0)["min_accuracy"], 0.0)
        self.assertEqual(rc.make_contract(1, 1, 1)["min_accuracy"], 1.0)

    # 非数は TypeError になることを確認する
    def test_non_number_raises_type_error(self):
        with self.assertRaises(TypeError):
            rc.make_contract("10", 2, 0.5)

    # bool は ValueError になることを確認する
    def test_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            rc.make_contract(True, 2, 0.5)

    # NaN と inf は ValueError になることを確認する
    def test_nan_and_inf_raise_value_error(self):
        with self.assertRaises(ValueError):
            rc.make_contract(math.nan, 2, 0.5)
        with self.assertRaises(ValueError):
            rc.make_contract(10, math.inf, 0.5)

    # 時間・メモリが 0 以下、または精度が範囲外なら ValueError になることを確認する
    def test_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            rc.make_contract(0, 2, 0.5)
        with self.assertRaises(ValueError):
            rc.make_contract(10, -1, 0.5)
        with self.assertRaises(ValueError):
            rc.make_contract(10, 2, 1.01)
        with self.assertRaises(ValueError):
            rc.make_contract(10, 2, -0.1)


class CheckWithinTest(unittest.TestCase):
    # 試験用の契約を作る
    def setUp(self):
        self.contract = rc.make_contract(10, 2, 0.5)

    # 範囲内では違反が空リストになることを確認する
    def test_inside_returns_empty(self):
        self.assertEqual(
            rc.check_within(self.contract, {"seconds": 5, "memory_gb": 1, "accuracy": 0.9}),
            [],
        )

    # 精度が下限と同じ値の時は違反にならないことを確認する
    def test_accuracy_equal_to_min_is_allowed(self):
        self.assertEqual(
            rc.check_within(self.contract, {"seconds": 5, "memory_gb": 1, "accuracy": 0.5}),
            [],
        )

    # 時間・メモリ・精度がそれぞれ違反した時に、日本語の違反が返ることを確認する
    def test_each_violation_reported(self):
        violations = rc.check_within(
            self.contract, {"seconds": 11, "memory_gb": 3, "accuracy": 0.4}
        )
        self.assertEqual(len(violations), 3)
        self.assertTrue(any("時間" in v for v in violations))
        self.assertTrue(any("メモリ" in v for v in violations))
        self.assertTrue(any("精度" in v for v in violations))

    # 時間の上限ちょうどは違反にならないことを確認する
    def test_seconds_equal_to_max_is_allowed(self):
        self.assertEqual(
            rc.check_within(self.contract, {"seconds": 10, "memory_gb": 2, "accuracy": 1}),
            [],
        )

    # キーが欠けている時は ValueError になることを確認する
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            rc.check_within(self.contract, {"seconds": 1, "memory_gb": 1})

    # 計測値が辞書でない時は TypeError になることを確認する
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            rc.check_within(self.contract, [1, 1, 1])


class TradeScoreTest(unittest.TestCase):
    # 試験用の契約を作る
    def setUp(self):
        self.contract = rc.make_contract(10, 2, 0.5)

    # 範囲内では 1.0 になることを確認する
    def test_inside_is_one(self):
        score = rc.trade_score({"seconds": 5, "memory_gb": 1, "accuracy": 0.9}, self.contract)
        self.assertEqual(score, 1.0)

    # 範囲外の点数が 0 以上 1 未満になることを確認する
    def test_outside_is_below_one(self):
        score = rc.trade_score({"seconds": 20, "memory_gb": 1, "accuracy": 0.9}, self.contract)
        self.assertGreaterEqual(score, 0.0)
        self.assertLess(score, 1.0)
        # 時間係数 10/20 = 0.5、メモリ係数 1.0、精度係数 0.9/0.5 = 1.8 の積は 0.9
        self.assertAlmostEqual(score, 0.9)

    # 積が 1 を超える時でも、点数は 0.999 に抑えられることを確認する
    def test_capped_at_0999(self):
        # 時間係数 10/11 に精度係数 1.0/0.5 = 2.0 を掛けると 1 を超えるため頭打ちになる
        score = rc.trade_score({"seconds": 11, "memory_gb": 1, "accuracy": 1.0}, self.contract)
        self.assertEqual(score, 0.999)

    # min_accuracy が 0 の契約では ValueError になることを確認する
    def test_zero_min_accuracy_raises(self):
        contract = rc.make_contract(10, 2, 0)
        with self.assertRaises(ValueError):
            rc.trade_score({"seconds": 1, "memory_gb": 1, "accuracy": 0.5}, contract)

    # キーが欠けている時は ValueError になることを確認する
    def test_missing_key_raises(self):
        with self.assertRaises(ValueError):
            rc.trade_score({"seconds": 1}, self.contract)


class PickBestTest(unittest.TestCase):
    # 試験用の契約を作る
    def setUp(self):
        self.contract = rc.make_contract(10, 2, 0.5)

    # 範囲内の候補があれば、その中で選ばれることを確認する
    def test_prefers_inside_candidate(self):
        candidates = [
            {"name": "slow", "seconds": 30, "memory_gb": 1, "accuracy": 0.9},
            {"name": "ok", "seconds": 5, "memory_gb": 1, "accuracy": 0.7},
        ]
        self.assertEqual(rc.pick_best(candidates, self.contract)["name"], "ok")

    # 同点の時は先に出てきた候補が選ばれることを確認する
    def test_tie_returns_first(self):
        candidates = [
            {"name": "first", "seconds": 5, "memory_gb": 1, "accuracy": 0.7},
            {"name": "second", "seconds": 5, "memory_gb": 1, "accuracy": 0.7},
        ]
        self.assertEqual(rc.pick_best(candidates, self.contract)["name"], "first")

    # 空のリストは ValueError になることを確認する
    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            rc.pick_best([], self.contract)

    # name を含まない候補は ValueError になることを確認する
    def test_missing_name_raises(self):
        with self.assertRaises(ValueError):
            rc.pick_best([{"seconds": 1, "memory_gb": 1, "accuracy": 0.9}], self.contract)

    # リスト以外を渡すと TypeError になることを確認する
    def test_non_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            rc.pick_best({"name": "a"}, self.contract)


class ReportLineTest(unittest.TestCase):
    # 試験用の契約を作る
    def setUp(self):
        self.contract = rc.make_contract(10, 2, 0.5)

    # 契約内の時は「契約内」を含む 1 行になることを確認する
    def test_inside_line(self):
        line = rc.report_line("A", {"seconds": 5, "memory_gb": 1, "accuracy": 0.9}, self.contract)
        self.assertIn("契約内", line)
        self.assertNotIn("\n", line)

    # 契約外の時は違反内容を含む 1 行になることを確認する
    def test_outside_line_contains_violation(self):
        line = rc.report_line("B", {"seconds": 20, "memory_gb": 1, "accuracy": 0.9}, self.contract)
        self.assertIn("契約外", line)
        self.assertIn("時間", line)
        self.assertNotIn("\n", line)

    # 名前が文字列でない時は TypeError になることを確認する
    def test_non_str_name_raises(self):
        with self.assertRaises(TypeError):
            rc.report_line(1, {"seconds": 1, "memory_gb": 1, "accuracy": 1}, self.contract)


if __name__ == "__main__":
    unittest.main()
