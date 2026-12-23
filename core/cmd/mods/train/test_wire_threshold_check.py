# wire_threshold_check の試験（unittest）。正常系（範囲内の float と int）、境界（0.0 と 1.0）、範囲外（ok:false）、NaN、必須キー欠落、bool と文字列と None の型違い、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、余分なキーの無視、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_threshold_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の float と int で ok が True になることを確かめる","0.0 と 1.0 の境界が範囲内になることを確かめる","範囲外の値で ok が False と問題文が返ることを確かめる","NaN が範囲外（ok が False）になることを確かめる","threshold キーが無い時に ValueError になることを確かめる","bool・文字列・None の型違いで ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","余分なキーが無視されることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_threshold_check as wire


class TestWireThresholdCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の float（0.5）なら ok が True で problems は空
    def test_run_in_range_float_is_ok(self):
        result = wire.run({"threshold": 0.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 範囲内の int（0）は float の引数として受け入れられ、ok が True になる
    def test_run_int_is_accepted_for_float_slot(self):
        result = wire.run({"threshold": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 0.0 と 1.0 はどちらも範囲内として ok が True になる
    def test_run_boundaries_are_in_range(self):
        for value in (0.0, 1.0):
            with self.subTest(value=value):
                self.assertTrue(wire.run({"threshold": value})["ok"])

    # 範囲外: 1.5 は ok が False で、問題文が一件返る
    def test_run_above_range_reports_problem(self):
        result = wire.run({"threshold": 1.5})
        self.assertEqual(result, {"ok": False, "problems": ["閾値が範囲外"]})

    # 範囲外: 負の値は ok が False になる
    def test_run_below_range_reports_problem(self):
        result = wire.run({"threshold": -0.1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # NaN は比較が偽になるため範囲外（ok が False）として返る
    def test_run_nan_is_out_of_range(self):
        result = wire.run({"threshold": math.nan})
        self.assertFalse(result["ok"])

    # 必須キー（threshold）が無い時は ValueError にする
    def test_run_missing_threshold_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.5})

    # 省略: params を省略すると空の dict とみなされ、threshold が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # bool は数値の型違いとして ValueError にする（True と False の両方）
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"threshold": bad})

    # 型違い（文字列・None）は ValueError にする
    def test_run_non_numeric_raises_value_error(self):
        for bad in ("0.5", None, [0.5]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"threshold": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0.5])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda threshold: True):
            out = wire.run({"threshold": 0.5})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"threshold": 1.5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーは無視され、threshold だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"threshold": 0.2, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_threshold_check_op")


if __name__ == "__main__":
    unittest.main()
