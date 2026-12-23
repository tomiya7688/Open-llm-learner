# test_wire_series_check.py: wire_series_check の試験（unittest）。正常系（問題なし）、範囲外（基準の欠落・空の系列・数でない要素・非有限の数）、必須キー欠落、型違い（series が dict でない・baseline が str でない・系列の値が list でない）、baseline が空、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_series_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["問題が無い系列で ok が True になることを確かめる","基準の系列が無い時に問題の説明が入ることを確かめる","空の系列・数でない要素・非有限の数が問題になることを確かめる","必須キー（series・baseline）が無い時に ValueError になることを確かめる","型が違う時（series が dict でない、baseline が str でない、系列の値が list でない）に例外になることを確かめる","baseline が空の時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_series_check as wire


class TestWireSeriesCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 基準を含み、すべて有限の数の系列なら ok が True で problems は空
    def test_run_ok_when_series_valid(self):
        result = wire.run({"series": {"base": [1, 2.5], "b": [3]}, "baseline": "base"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 基準の系列が無い時は問題の説明が一件入る
    def test_run_reports_missing_baseline(self):
        result = wire.run({"series": {"a": [1]}, "baseline": "base"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["基準の系列 'base' がありません"])

    # 範囲外: 空の系列は問題として説明に入る
    def test_run_reports_empty_series(self):
        result = wire.run({"series": {"base": []}, "baseline": "base"})
        self.assertFalse(result["ok"])
        self.assertIn("系列 'base' が空です", result["problems"])

    # 範囲外: 数でない要素（文字列・bool）は問題として説明に入る
    def test_run_reports_non_number_elements(self):
        result = wire.run({"series": {"base": [1, "x", True]}, "baseline": "base"})
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["problems"],
            ["系列 'base' の 1 番目が数ではありません", "系列 'base' の 2 番目が数ではありません"],
        )

    # 範囲外: 有限でない数（nan・inf）は問題として説明に入る
    def test_run_reports_non_finite_numbers(self):
        result = wire.run({"series": {"base": [float("nan"), float("inf")]}, "baseline": "base"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)

    # 範囲外: 系列名が空白だけなら問題として説明に入る
    def test_run_reports_blank_series_name(self):
        result = wire.run({"series": {"base": [1], " ": [1]}, "baseline": "base"})
        self.assertFalse(result["ok"])
        self.assertIn("系列名が空です", result["problems"])

    # 境界: 空の series は基準の欠落として問題が一件入る（例外にしない）
    def test_run_empty_series_dict_reports_missing_baseline(self):
        result = wire.run({"series": {}, "baseline": "base"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 必須キー（series）が無い時は ValueError にする
    def test_run_missing_series_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"baseline": "base"})

    # 必須キー（baseline）が無い時は ValueError にする
    def test_run_missing_baseline_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"series": {"base": [1]}})

    # 省略: params を省略すると空の dict とみなされ、series が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（series が dict でない）は ValueError にする（規格どおり、包み層で型違いを検出する）
    def test_run_non_dict_series_raises_value_error(self):
        for bad in (["base"], "base", 1):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"series": bad, "baseline": "base"})

    # 型が違う時（baseline が str でない）は ValueError にする（規格どおり、包み層で型違いを検出する）
    def test_run_non_str_baseline_raises_value_error(self):
        for bad in (1, None, ["base"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"series": {"base": [1]}, "baseline": bad})

    # 型が違う時（系列の値が list でない）は neo 側の TypeError にする
    def test_run_non_list_values_raise_type_error(self):
        with self.assertRaises(TypeError):
            wire.run({"series": {"base": (1, 2)}, "baseline": "base"})

    # 範囲外: baseline が空の文字列なら neo 側の ValueError にする
    def test_run_empty_baseline_raises_value_error(self):
        for bad in ("", "  "):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"series": {"base": [1]}, "baseline": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"series": {}, "baseline": "base"}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda series, baseline: True):
            out = wire.run({"series": {"base": [1]}, "baseline": "base"})
        self.assertEqual(out, {"result": True})

    # run は params と内側の系列を変更しない
    def test_run_does_not_modify_params(self):
        params = {"series": {"a": [1, "x"]}, "baseline": "base"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_series_check_op")


if __name__ == "__main__":
    unittest.main()
