# wire_throttle_ratio_check の試験（unittest）。正常系（範囲内・境界）、範囲外（下限未満・上限超過・NaN）、型違い（bool・文字列・None）、必須キー欠落、int の受け入れ、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_throttle_ratio_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True になることを確かめる","境界値 0.05 と 1.0 が範囲内になることを確かめる","範囲外の値で ok が False と問題の一覧になることを確かめる","NaN が範囲外として扱われることを確かめる","float の引数に int を渡しても受け入れられることを確かめる","bool・文字列・None の型違いで ValueError になることを確かめる","必須キー（ratio）が無い時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_throttle_ratio_check as wire


class TestWireThrottleRatioCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・型違いと OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の値なら ok が True で problems が空になる
    def test_run_ok_for_value_in_range(self):
        result = wire.run({"ratio": 0.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 0.05 と上限 1.0 はどちらも範囲内になる
    def test_run_accepts_both_boundaries(self):
        for value in (0.05, 1.0):
            with self.subTest(value=value):
                self.assertEqual(wire.run({"ratio": value}), {"ok": True, "problems": []})

    # 範囲外: 下限未満は ok が False で問題が一件入る
    def test_run_below_minimum_reports_problem(self):
        result = wire.run({"ratio": 0.04})
        self.assertEqual(result, {"ok": False, "problems": ["使う割合が範囲外"]})

    # 範囲外: 上限超過は ok が False で問題が一件入る
    def test_run_above_maximum_reports_problem(self):
        result = wire.run({"ratio": 1.01})
        self.assertEqual(result, {"ok": False, "problems": ["使う割合が範囲外"]})

    # 範囲外: NaN は範囲外として扱われる
    def test_run_nan_is_out_of_range(self):
        result = wire.run({"ratio": math.nan})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["使う割合が範囲外"])

    # 受け入れ: float の引数に int を渡しても受け入れられる（1 は上限の 1.0 と同じ範囲内）
    def test_run_accepts_int_for_float_slot(self):
        self.assertEqual(wire.run({"ratio": 1}), {"ok": True, "problems": []})

    # 型違い: bool は数値の引数として ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"ratio": bad})

    # 型違い: 文字列や None は ValueError にする
    def test_run_non_numeric_raises_value_error(self):
        for bad in ("0.5", None, [0.5]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"ratio": bad})

    # 必須キー（ratio）が無い時は ValueError にする（省略時の空 dict も同じ）
    def test_run_missing_ratio_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.5})
        with self.assertRaises(ValueError):
            wire.run()

    # 型違い: params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0.5])

    # 型違い: params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 包み: 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda ratio: True):
            out = wire.run({"ratio": 0.5})
        self.assertEqual(out, {"result": True})

    # 変更: run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"ratio": 0.5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_throttle_ratio_check_op")


if __name__ == "__main__":
    unittest.main()
