"""issue143_compare の単体試験。"""

import unittest

from issue143_compare import (
    fair_budget_check,
    forgetting,
    paired_win_rate,
    preference_margin,
)


# {"責務":"issue143_compare の指標関数に対する単体試験をまとめる","処理":["勝率・忘却量・選好マージン・公平予算の各指標を検証する","正常系と異常系（長さ不一致・空・型不正・範囲外）を確認する"],"引数":{},"戻り値":"なし（unittest.TestCase の派生クラス）","エラー":"検証に失敗した時は unittest の失敗として報告される"}
class Issue143CompareTest(unittest.TestCase):
    # {"責務":"勝率の基本的な集計（勝ち・負け・引き分け）を確認する","処理":["A が2勝、B が1勝、1引き分けの入力を与える","wins_a・wins_b・ties・rate_a を検証する"],"引数":{},"戻り値":"なし","エラー":"値が一致しない時は失敗する"}
    def test_paired_win_rate_counts(self):
        r = paired_win_rate([3, 2, 1, 5], [1, 1, 4, 5])
        self.assertEqual(r, {"wins_a": 2, "wins_b": 1, "ties": 1, "rate_a": 0.6667})

    # {"責務":"全員が同点の時に勝率が 0.5 になることを確認する","処理":["全要素が等しい入力を与える","rate_a が 0.5、ties が要素数になることを検証する"],"引数":{},"戻り値":"なし","エラー":"値が一致しない時は失敗する"}
    def test_paired_win_rate_all_ties_is_half(self):
        r = paired_win_rate([1.0, 2.0], [1.0, 2.0])
        self.assertEqual(r["rate_a"], 0.5)
        self.assertEqual(r["ties"], 2)

    # {"責務":"B が全勝の時に A の勝率が 0 になることを確認する","処理":["B が全要素で上回る入力を与える","rate_a が 0.0 になることを検証する"],"引数":{},"戻り値":"なし","エラー":"値が一致しない時は失敗する"}
    def test_paired_win_rate_all_loss(self):
        r = paired_win_rate([0, 0, 0], [1, 1, 1])
        self.assertEqual(r["rate_a"], 0.0)
        self.assertEqual(r["wins_b"], 3)

    # {"責務":"勝率が小数4桁に丸められることを確認する","処理":["1勝2敗の入力を与える","rate_a が 0.3333 になることを検証する"],"引数":{},"戻り値":"なし","エラー":"値が一致しない時は失敗する"}
    def test_paired_win_rate_rounds_to_4_digits(self):
        r = paired_win_rate([2, 0, 0], [1, 1, 1])
        self.assertEqual(r["rate_a"], 0.3333)

    # {"責務":"勝ちが1つもない時（全て引き分け）は 0.5 になることを確認する","処理":["全要素が同点の入力を与える","wins_a と wins_b が 0 で rate_a が 0.5 になることを検証する"],"引数":{},"戻り値":"なし","エラー":"値が一致しない時は失敗する"}
    def test_paired_win_rate_no_decided_pairs(self):
        r = paired_win_rate([0.5], [0.5])
        self.assertEqual((r["wins_a"], r["wins_b"], r["rate_a"]), (0, 0, 0.5))

    # {"責務":"長さの違う列を paired_win_rate が拒否することを確認する","処理":["長さ2と長さ1の列を与える","ValueError が送出されることを検証する"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ失敗する"}
    def test_paired_win_rate_rejects_unequal_length(self):
        with self.assertRaises(ValueError):
            paired_win_rate([1, 2], [1])

    # {"責務":"空の列を paired_win_rate が拒否することを確認する","処理":["空リストを与える","ValueError が送出されることを検証する"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ失敗する"}
    def test_paired_win_rate_rejects_empty(self):
        with self.assertRaises(ValueError):
            paired_win_rate([], [])

    # {"責務":"NaN や bool を含む列を paired_win_rate が拒否することを確認する","処理":["NaN を含む列と bool を含む列を与える","ValueError が送出されることを検証する"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ失敗する"}
    def test_paired_win_rate_rejects_nonfinite_and_bool(self):
        with self.assertRaises(ValueError):
            paired_win_rate([float("nan")], [1.0])
        with self.assertRaises(ValueError):
            paired_win_rate([True], [0])

    # {"責務":"忘却量が学習前後の差の平均になることを確認する","処理":["before と after を与える","平均差 0.15 になることを検証する"],"引数":{},"戻り値":"なし","エラー":"値が一致しない時は失敗する"}
    def test_forgetting_mean_difference(self):
        self.assertEqual(forgetting([0.9, 0.8], [0.8, 0.7]), 0.1)

    # {"責務":"性能が向上した時に忘却量が負になることを確認する","処理":["after が before を上回る入力を与える","負の平均値が返ることを検証する"],"引数":{},"戻り値":"なし","エラー":"値が一致しない時は失敗する"}
    def test_forgetting_negative_when_improved(self):
        self.assertEqual(forgetting([0.5], [0.75]), -0.25)

    # {"責務":"忘却量が小数4桁に丸められることを確認する","処理":["割り切れない差の入力を与える","4桁に丸められた値を検証する"],"引数":{},"戻り値":"なし","エラー":"値が一致しない時は失敗する"}
    def test_forgetting_rounds_to_4_digits(self):
        self.assertEqual(forgetting([1.0, 1.0, 1.0], [0.0, 0.0, 0.6667]), 0.7778)

    # {"責務":"範囲外（1超）の値を forgetting が拒否することを確認する","処理":["before に 1.5 を含む入力を与える","ValueError が送出されることを検証する"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ失敗する"}
    def test_forgetting_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            forgetting([1.5], [0.5])

    # {"責務":"長さの違う列を forgetting が拒否することを確認する","処理":["before と after の長さを変えて与える","ValueError が送出されることを検証する"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ失敗する"}
    def test_forgetting_rejects_unequal_length(self):
        with self.assertRaises(ValueError):
            forgetting([0.5, 0.5], [0.5])

    # {"責務":"選好マージンが chosen - rejected の平均になることを確認する","処理":["chosen と rejected を与える","平均差 1.0 になることを検証する"],"引数":{},"戻り値":"なし","エラー":"値が一致しない時は失敗する"}
    def test_preference_margin_mean(self):
        self.assertAlmostEqual(preference_margin([2.0, 3.0], [1.0, 1.0]), 1.5)

    # {"責務":"選好マージンが負になる場合を確認する","処理":["rejected が chosen を上回る入力を与える","負の値が返ることを検証する"],"引数":{},"戻り値":"なし","エラー":"値が一致しない時は失敗する"}
    def test_preference_margin_negative(self):
        self.assertAlmostEqual(preference_margin([0.0], [0.5]), -0.5)

    # {"責務":"選好マージンが空の入力を拒否することを確認する","処理":["空リストを与える","ValueError が送出されることを検証する"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ失敗する"}
    def test_preference_margin_rejects_empty(self):
        with self.assertRaises(ValueError):
            preference_margin([], [])

    # {"責務":"同じ整数の予算が公平と判定されることを確認する","処理":["全手法が 1000 の予算を与える","True が返ることを検証する"],"引数":{},"戻り値":"なし","エラー":"値が一致しない時は失敗する"}
    def test_fair_budget_equal_is_true(self):
        self.assertTrue(fair_budget_check([1000, 1000, 1000]))

    # {"責務":"予算が1つでも違えば不公平と判定されることを確認する","処理":["予算に差がある入力を与える","False が返ることを検証する"],"引数":{},"戻り値":"なし","エラー":"値が一致しない時は失敗する"}
    def test_fair_budget_unequal_is_false(self):
        self.assertFalse(fair_budget_check([1000, 999]))

    # {"責務":"予算が0以下の時に不公平と判定されることを確認する","処理":["全て0の予算を与える","False が返ることを検証する"],"引数":{},"戻り値":"なし","エラー":"値が一致しない時は失敗する"}
    def test_fair_budget_zero_is_false(self):
        self.assertFalse(fair_budget_check([0, 0]))

    # {"責務":"bool の予算を fair_budget_check が拒否することを確認する","処理":["True を含む予算列を与える","ValueError が送出されることを検証する"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ失敗する"}
    def test_fair_budget_rejects_bool(self):
        with self.assertRaises(ValueError):
            fair_budget_check([True, True])

    # {"責務":"空の予算列を fair_budget_check が拒否することを確認する","処理":["空リストを与える","ValueError が送出されることを検証する"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ失敗する"}
    def test_fair_budget_rejects_empty(self):
        with self.assertRaises(ValueError):
            fair_budget_check([])

    # {"責務":"小数の予算を fair_budget_check が拒否することを確認する","処理":["float を含む予算列を与える","ValueError が送出されることを検証する"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ失敗する"}
    def test_fair_budget_rejects_float(self):
        with self.assertRaises(ValueError):
            fair_budget_check([1000.0, 1000.0])


if __name__ == "__main__":
    unittest.main()
