# wire_cpu_percent_check の試験（unittest）。正常系（低・中・高の段階）、境界（50 と 80）、範囲外（問題の一覧と段階が空）、NaN と無限大、必須キー欠落、型違い（文字列・None・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_cpu_percent_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["低い使用率で ok が True と段階「低」になることを確かめる","境界の 50 は「中」、80 は「高」になることを確かめる","int の 100 を受け入れ「高」になることを確かめる","範囲外の値は ok が False・problems が一件・level が空になることを確かめる","NaN と無限大は ok が False になることを確かめる","percent が無い時、または None の時に ValueError になることを確かめる","型が違う時（文字列・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_cpu_percent_check as wire


class TestWireCpuPercentCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 低い使用率（10.0）は ok が True で段階「低」になる
    def test_run_low_level(self):
        result = wire.run({"percent": 10.0})
        self.assertEqual(result, {"ok": True, "problems": [], "level": "低"})

    # 正常系: 高い使用率（95.5）は段階「高」になる
    def test_run_high_level(self):
        result = wire.run({"percent": 95.5})
        self.assertEqual(result, {"ok": True, "problems": [], "level": "高"})

    # 境界: 50 ちょうどは「中」に含まれる
    def test_run_boundary_50_is_medium(self):
        result = wire.run({"percent": 50.0})
        self.assertEqual(result["level"], "中")
        self.assertTrue(result["ok"])

    # 境界: 80 ちょうどは「高」に含まれる
    def test_run_boundary_80_is_high(self):
        result = wire.run({"percent": 80.0})
        self.assertEqual(result["level"], "高")
        self.assertTrue(result["ok"])

    # 境界: 0 と 100 は範囲内として扱われる
    def test_run_range_edges_are_ok(self):
        self.assertEqual(wire.run({"percent": 0.0})["level"], "低")
        self.assertEqual(wire.run({"percent": 100.0})["level"], "高")

    # 正常系: int の値（100）も float の引数として受け入れられる
    def test_run_accepts_int(self):
        result = wire.run({"percent": 100})
        self.assertEqual(result, {"ok": True, "problems": [], "level": "高"})

    # 範囲外: 101 は ok が False・問題が一件・段階が空文字になる
    def test_run_out_of_range_reports_problem(self):
        result = wire.run({"percent": 101})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertEqual(result["level"], "")

    # 範囲外: 負の値も範囲外として ok が False になる
    def test_run_negative_is_out_of_range(self):
        result = wire.run({"percent": -0.5})
        self.assertFalse(result["ok"])
        self.assertEqual(result["level"], "")

    # 範囲外: NaN と無限大は ok が False になる
    def test_run_nan_and_inf_are_not_ok(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad=bad):
                result = wire.run({"percent": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(result["level"], "")

    # 省略: params を省略すると空の dict とみなされ、percent が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（percent）が無い時は ValueError にする
    def test_run_missing_percent_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 10.0})

    # 必須キーの値が None の時は型違いとして ValueError にする
    def test_run_none_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"percent": None})

    # 型が違う時（文字列など）は ValueError にする
    def test_run_string_value_raises_value_error(self):
        for bad in ("50", "high", [50.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"percent": bad})

    # 型が違う時（bool）は数値として扱わず ValueError にする
    def test_run_bool_value_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"percent": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"percent": 10.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda percent: True):
            out = wire.run({"percent": 10.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"percent": 101}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_cpu_percent_check_op")


if __name__ == "__main__":
    unittest.main()
