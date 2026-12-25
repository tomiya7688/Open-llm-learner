"""estimate_check.py の単体試験です。"""

import unittest

import estimate_check


# {"責務":"estimate_check の比較・読込・集計の挙動を検証する","処理":["既知の数値で差・比・判定を確かめる","境界値（±10%）を確かめる","不正な入力で ValueError が出ることを確かめる"],"引数":{},"戻り値":"なし（unittest の結果で判定）","エラー":"検証に失敗した場合は unittest が失敗として報告する"}
class EstimateCheckTest(unittest.TestCase):

    # {"責務":"差と比の式を既知値で検証する","処理":["実測が多い場合の差と比を求める","差が 20 になり比が 1.2 になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_difference_and_ratio_with_known_numbers(self):
        got = estimate_check.compare_estimate(100, 120)
        self.assertEqual(got["difference"], 20)
        self.assertEqual(got["ratio"], 1.2)
        self.assertFalse(got["within_tolerance"])

    # {"責務":"実測が少ない場合の差の符号を検証する","処理":["実測が見積もりより少ない時に差が負になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"符号が一致しない場合は失敗する"}
    def test_negative_difference_when_measured_is_smaller(self):
        got = estimate_check.compare_estimate(200, 150)
        self.assertEqual(got["difference"], -50)
        self.assertEqual(got["ratio"], 0.75)

    # {"責務":"ちょうど10%の境界を許容内とすることを検証する","処理":["実測が 110 の時に許容内になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"判定が一致しない場合は失敗する"}
    def test_upper_boundary_is_within(self):
        self.assertTrue(estimate_check.compare_estimate(100, 110)["within_tolerance"])

    # {"責務":"下側10%の境界を許容内とすることを検証する","処理":["実測が 90 の時に許容内になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"判定が一致しない場合は失敗する"}
    def test_lower_boundary_is_within(self):
        self.assertTrue(estimate_check.compare_estimate(100, 90)["within_tolerance"])

    # {"責務":"10%を超えた場合に許容外となることを検証する","処理":["実測が 111 の時に許容外になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"判定が一致しない場合は失敗する"}
    def test_just_over_boundary_is_outside(self):
        self.assertFalse(estimate_check.compare_estimate(100, 111)["within_tolerance"])

    # {"責務":"一致の場合を検証する","処理":["実測と見積もりが同じ時に差が 0、比が 1.0、許容内になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_exact_match(self):
        got = estimate_check.compare_estimate(500, 500)
        self.assertEqual(got, {"difference": 0, "ratio": 1.0, "within_tolerance": True})

    # {"責務":"比が小数4桁に丸められることを検証する","処理":["1/3 の比が 0.3333 になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"丸めが一致しない場合は失敗する"}
    def test_ratio_is_rounded_to_four_decimals(self):
        got = estimate_check.compare_estimate(300, 100)
        self.assertEqual(got["ratio"], 0.3333)

    # {"責務":"見積もりが0の時に拒否されることを検証する","処理":["見積もりが 0 の時に ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_zero_estimate_is_rejected(self):
        with self.assertRaises(ValueError):
            estimate_check.compare_estimate(0, 10)

    # {"責務":"負の値が拒否されることを検証する","処理":["見積もりと実測が負の時に ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_negative_values_are_rejected(self):
        with self.assertRaises(ValueError):
            estimate_check.compare_estimate(-1, 10)
        with self.assertRaises(ValueError):
            estimate_check.compare_estimate(10, -1)

    # {"責務":"bool と小数が拒否されることを検証する","処理":["bool と float を渡した時に ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_bool_and_float_are_rejected(self):
        with self.assertRaises(ValueError):
            estimate_check.compare_estimate(True, 10)
        with self.assertRaises(ValueError):
            estimate_check.compare_estimate(10, 1.5)

    # {"責務":"正しい行の読込を検証する","処理":["JSON の行を辞書の列にできることを確かめる"],"引数":{},"戻り値":"なし","エラー":"読込結果が一致しない場合は失敗する"}
    def test_load_records_reads_valid_lines(self):
        lines = ['{"estimate": 100, "measured": 105}', '{"estimate": 200, "measured": 190}']
        got = estimate_check.load_records(lines)
        self.assertEqual(got, [
            {"estimate": 100, "measured": 105},
            {"estimate": 200, "measured": 190},
        ])

    # {"責務":"空行が読み飛ばされることを検証する","処理":["空行と空白だけの行を含めても件数が変わらないことを確かめる"],"引数":{},"戻り値":"なし","エラー":"件数が一致しない場合は失敗する"}
    def test_load_records_skips_blank_lines(self):
        lines = ['', '   ', '{"estimate": 1, "measured": 2}', '\n']
        self.assertEqual(len(estimate_check.load_records(lines)), 1)

    # {"責務":"不正な JSON の行番号つきエラーを検証する","処理":["壊れた JSON の行番号が文言に入ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"文言が一致しない場合は失敗する"}
    def test_load_records_reports_line_number_for_bad_json(self):
        lines = ['{"estimate": 1, "measured": 2}', '{bad']
        with self.assertRaises(ValueError) as cm:
            estimate_check.load_records(lines)
        self.assertIn("2行目", str(cm.exception))

    # {"責務":"JSON オブジェクトでない行の拒否を検証する","処理":["配列の行が ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_load_records_rejects_non_object(self):
        with self.assertRaises(ValueError):
            estimate_check.load_records(['[1, 2]'])

    # {"責務":"必要な項目の欠落の拒否を検証する","処理":["measured が無い行で行番号つきの ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_load_records_rejects_missing_key(self):
        with self.assertRaises(ValueError) as cm:
            estimate_check.load_records(['{"estimate": 1}'])
        self.assertIn("1行目", str(cm.exception))

    # {"責務":"項目の型の拒否を検証する","処理":["文字列の値や bool の値が ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_load_records_rejects_bad_value_types(self):
        with self.assertRaises(ValueError):
            estimate_check.load_records(['{"estimate": "1", "measured": 2}'])
        with self.assertRaises(ValueError):
            estimate_check.load_records(['{"estimate": true, "measured": 2}'])

    # {"責務":"負の値の拒否を検証する","処理":["負の実測が含まれる行が ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_load_records_rejects_negative_value(self):
        with self.assertRaises(ValueError):
            estimate_check.load_records(['{"estimate": 1, "measured": -2}'])

    # {"責務":"集計の件数と最大誤差を既知値で検証する","処理":["10% と 30% の誤差の記録から最大誤差 0.3 を得ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_summarize_counts_and_max_error(self):
        records = [
            {"estimate": 100, "measured": 110},
            {"estimate": 100, "measured": 70},
        ]
        got = estimate_check.summarize(records)
        self.assertEqual(got["count"], 2)
        self.assertEqual(got["max_abs_ratio_error"], 0.3)
        self.assertFalse(got["all_within"])

    # {"責務":"全件許容内の集計を検証する","処理":["全件が許容内の時に all_within が True になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_summarize_all_within(self):
        records = [
            {"estimate": 100, "measured": 100},
            {"estimate": 100, "measured": 95},
        ]
        got = estimate_check.summarize(records)
        self.assertTrue(got["all_within"])
        self.assertEqual(got["max_abs_ratio_error"], 0.05)

    # {"責務":"空の記録の拒否を検証する","処理":["空の列で ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_summarize_rejects_empty(self):
        with self.assertRaises(ValueError):
            estimate_check.summarize([])

    # {"責務":"見積もりが0の記録の拒否を検証する","処理":["見積もりが 0 の記録で ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_summarize_rejects_zero_estimate(self):
        with self.assertRaises(ValueError):
            estimate_check.summarize([{"estimate": 0, "measured": 1}])

    # {"責務":"読込から集計までの流れを検証する","処理":["行を読み込んでそのまま集計できることを確かめる"],"引数":{},"戻り値":"なし","エラー":"件数や判定が一致しない場合は失敗する"}
    def test_load_then_summarize(self):
        lines = ['{"estimate": 1000, "measured": 1050}', '{"estimate": 1000, "measured": 1000}']
        got = estimate_check.summarize(estimate_check.load_records(lines))
        self.assertEqual(got, {"count": 2, "max_abs_ratio_error": 0.05, "all_within": True})


if __name__ == "__main__":
    unittest.main()
