"""Issue #169 の取捨選択の純粋関数を確かめる試験です。"""

import math
import unittest

import issue169_tradeoff as t


class ChooseStrategyTest(unittest.TestCase):
    # {"責務": "choose_strategy が RAM 予算と単価の比較どおりに戦略を選ぶことを確かめる", "処理": ["保持・再計算・外部退避の各分岐を検査する", "境界値と不正な入力を検査する"], "引数": {}, "戻り値": "なし", "副作用": "なし", "エラー": "失敗時は unittest の失敗", "補足": "学習の状態には触れない"}

    def test_keep_when_fits_in_budget(self):
        # 必要量が予算以下なら keep になることを確かめる
        self.assertEqual(t.choose_strategy(100, 100, 1.0, 1.0), "keep")

    def test_keep_when_nothing_needed(self):
        # 必要量が 0 なら予算が 0 でも keep になることを確かめる
        self.assertEqual(t.choose_strategy(0, 0, 9.0, 0.0), "keep")

    def test_recompute_when_cheaper_than_disk(self):
        # 予算を超え、再計算の単価が外部以下なら recompute になることを確かめる
        self.assertEqual(t.choose_strategy(200, 100, 1e-9, 1e-6), "recompute")

    def test_recompute_on_equal_rates(self):
        # 単価が等しいときは recompute を選ぶことを確かめる
        self.assertEqual(t.choose_strategy(200, 100, 2e-6, 2e-6), "recompute")

    def test_external_when_recompute_is_slower(self):
        # 予算を超え、再計算の方が遅いなら external になることを確かめる
        self.assertEqual(t.choose_strategy(200, 100, 1e-5, 1e-6), "external")

    def test_rejects_bool(self):
        # bool が数値として通らないことを確かめる
        with self.assertRaises(ValueError):
            t.choose_strategy(True, 100, 1.0, 1.0)

    def test_rejects_negative_and_nonfinite(self):
        # 負の値と無限大が拒否されることを確かめる
        with self.assertRaises(ValueError):
            t.choose_strategy(-1, 100, 1.0, 1.0)
        with self.assertRaises(ValueError):
            t.choose_strategy(1, math.inf, 1.0, 1.0)


class TotalSecondsTest(unittest.TestCase):
    # {"責務": "total_seconds が戦略ごとの時間の式どおりに値を返すことを確かめる", "処理": ["keep・recompute・external の式を検査する", "不正な戦略名と数値を検査する"], "引数": {}, "戻り値": "なし", "副作用": "なし", "エラー": "失敗時は unittest の失敗", "補足": "学習の状態には触れない"}

    def test_keep_is_zero(self):
        # keep は追加の時間が 0 秒であることを確かめる
        self.assertEqual(t.total_seconds("keep", 1000, 1.0, 1.0), 0.0)

    def test_recompute_uses_recompute_rate(self):
        # recompute は必要量と再計算の単価の積になることを確かめる
        self.assertAlmostEqual(t.total_seconds("recompute", 1000, 0.5, 2.0), 500.0)

    def test_external_uses_disk_rate(self):
        # external は必要量と外部の単価の積になることを確かめる
        self.assertAlmostEqual(t.total_seconds("external", 1000, 0.5, 2.0), 2000.0)

    def test_unknown_strategy_rejected(self):
        # 三つ以外の戦略名が拒否されることを確かめる
        with self.assertRaises(ValueError):
            t.total_seconds("swap", 1, 1.0, 1.0)

    def test_non_string_strategy_rejected(self):
        # 文字列でない戦略名が拒否されることを確かめる
        with self.assertRaises(ValueError):
            t.total_seconds(None, 1, 1.0, 1.0)


class CacheHitRateTest(unittest.TestCase):
    # {"責務": "cache_hit_rate が命中率を 4 桁に丸めて返し、不正な入力を拒否することを確かめる", "処理": ["通常の値と丸めを検査する", "範囲外の入力を検査する"], "引数": {}, "戻り値": "なし", "副作用": "なし", "エラー": "失敗時は unittest の失敗", "補足": "学習の状態には触れない"}

    def test_simple_rate(self):
        # 3 回中 2 回の命中が 0.6667 になることを確かめる
        self.assertEqual(t.cache_hit_rate(2, 3), 0.6667)

    def test_all_hits_and_no_hits(self):
        # 全件命中と全件失敗の境界値を確かめる
        self.assertEqual(t.cache_hit_rate(5, 5), 1.0)
        self.assertEqual(t.cache_hit_rate(0, 5), 0.0)

    def test_hits_above_lookups_rejected(self):
        # 命中数が参照数を超えると拒否されることを確かめる
        with self.assertRaises(ValueError):
            t.cache_hit_rate(4, 3)

    def test_zero_lookups_rejected(self):
        # 参照数が 0 のときは割れないので拒否されることを確かめる
        with self.assertRaises(ValueError):
            t.cache_hit_rate(0, 0)

    def test_float_count_rejected(self):
        # 整数でない命中数が拒否されることを確かめる
        with self.assertRaises(ValueError):
            t.cache_hit_rate(1.0, 2)


class BreakEvenBytesTest(unittest.TestCase):
    # {"責務": "break_even_bytes が境目の式と None の条件を守ることを確かめる", "処理": ["式どおりの値と予算による下限を検査する", "None になる条件を検査する", "不正な入力を検査する"], "引数": {}, "戻り値": "なし", "副作用": "なし", "エラー": "失敗時は unittest の失敗", "補足": "学習の状態には触れない"}

    def test_crossover_formula(self):
        # 固定費 10 秒、単価差 1 秒/バイトなら境目は 10 バイトになることを確かめる
        self.assertAlmostEqual(t.break_even_bytes(0, 2.0, 1.0, 10.0), 10.0)

    def test_budget_is_lower_bound(self):
        # 境目が予算より小さいときは予算の値を返すことを確かめる
        self.assertAlmostEqual(t.break_even_bytes(50, 2.0, 1.0, 10.0), 50.0)

    def test_none_when_disk_rate_zero(self):
        # 外部の単価が 0 のとき None になることを確かめる
        self.assertIsNone(t.break_even_bytes(10, 2.0, 0.0, 1.0))

    def test_none_when_recompute_not_slower(self):
        # 再計算の単価が外部以下のとき None になることを確かめる
        self.assertIsNone(t.break_even_bytes(10, 1.0, 1.0, 1.0))
        self.assertIsNone(t.break_even_bytes(10, 0.5, 1.0, 1.0))

    def test_rejects_negative_overhead(self):
        # 負の固定費が拒否されることを確かめる
        with self.assertRaises(ValueError):
            t.break_even_bytes(10, 2.0, 1.0, -1.0)


if __name__ == "__main__":
    unittest.main()
