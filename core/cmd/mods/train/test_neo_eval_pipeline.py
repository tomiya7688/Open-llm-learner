# neo_eval_pipeline の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_eval_pipeline import run_eval


# {"責務":{"RunEvalTest":"run_eval の要約と判定、基準の列の扱い、不正・空の入力を確かめる"},
#  "処理":["正常な列で要約と判定（差あり・保留）が出ることを確かめる","基準の列だけなら判定が空になることを確かめる","基準の列が無い・型や値が不正なら例外になることを確かめる","空の列の扱いを確かめる"]}
class RunEvalTest(unittest.TestCase):
    # 正常: 差が大きい列は「差あり」、基準の列は判定に入らない
    def test_large_difference_is_judged_as_difference(self):
        series = {"base": [1.0, 2.0, 3.0], "new": [5.0, 6.0, 7.0]}
        result = run_eval(series, "base")
        self.assertEqual(result["summary"]["base"], {"n": 3, "mean": 2.0, "stdev": 1.0})
        self.assertEqual(result["summary"]["new"], {"n": 3, "mean": 6.0, "stdev": 1.0})
        self.assertEqual(result["judgements"]["new"]["verdict"], "差あり")
        self.assertNotIn("base", result["judgements"])

    # 正常: 差が小さい列は「保留」
    def test_small_difference_is_held(self):
        series = {"base": [1.0, 2.0, 3.0], "new": [2.0, 2.5, 3.0]}
        result = run_eval(series, "base")
        self.assertEqual(result["judgements"]["new"]["verdict"], "保留")

    # 正常: 基準の列以外が無ければ、判定は空の辞書
    def test_only_baseline_gives_no_judgements(self):
        result = run_eval({"base": [1.0, 2.0]}, "base")
        self.assertEqual(result["judgements"], {})
        self.assertIn("base", result["summary"])

    # 正常: threshold_stdev を None で渡せば、通常どおり動く
    def test_threshold_none_is_accepted(self):
        series = {"base": [1.0, 2.0, 3.0], "new": [5.0, 6.0, 7.0]}
        result = run_eval(series, "base", None)
        self.assertEqual(result["judgements"]["new"]["verdict"], "差あり")

    # 不正: 基準の列が series に無ければ ValueError
    def test_missing_baseline_raises_value_error(self):
        with self.assertRaises(ValueError):
            run_eval({"new": [1.0, 2.0]}, "base")

    # 空: series が空の辞書なら、基準の列が無いので ValueError
    def test_empty_series_raises_value_error(self):
        with self.assertRaises(ValueError):
            run_eval({}, "base")

    # 不正: series が辞書でなければ TypeError
    def test_series_not_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            run_eval([[1.0, 2.0]], "base")

    # 不正: baseline が文字列でなければ TypeError
    def test_baseline_not_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            run_eval({"base": [1.0, 2.0]}, 0)

    # 不正: 列の名前が文字列でなければ TypeError
    def test_non_str_column_name_raises_type_error(self):
        with self.assertRaises(TypeError):
            run_eval({"base": [1.0, 2.0], 3: [1.0, 2.0]}, "base")

    # 不正: 値に bool が入れば TypeError
    def test_bool_value_raises_type_error(self):
        with self.assertRaises(TypeError):
            run_eval({"base": [True, 2.0]}, "base")

    # 不正: 値に NaN があれば ValueError
    def test_nan_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            run_eval({"base": [float("nan"), 2.0]}, "base")

    # 空: 空の列は要約できないので ValueError
    def test_empty_column_raises_value_error(self):
        with self.assertRaises(ValueError):
            run_eval({"base": []}, "base")

    # 不正: 基準以外の列が 1 件だけなら、比べられないので ValueError
    def test_single_value_column_raises_value_error(self):
        with self.assertRaises(ValueError):
            run_eval({"base": [1.0, 2.0], "new": [3.0]}, "base")

    # 不正: threshold_stdev に数値を渡すと、未対応として ValueError
    def test_threshold_number_raises_value_error(self):
        series = {"base": [1.0, 2.0, 3.0], "new": [5.0, 6.0, 7.0]}
        with self.assertRaises(ValueError):
            run_eval(series, "base", 0.5)

    # 不正: threshold_stdev が数でなければ TypeError
    def test_threshold_text_raises_type_error(self):
        series = {"base": [1.0, 2.0, 3.0], "new": [5.0, 6.0, 7.0]}
        with self.assertRaises(TypeError):
            run_eval(series, "base", "0.5")


if __name__ == "__main__":
    unittest.main()
