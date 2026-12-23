# wire_train_dropout_check の試験（unittest）。正常系（範囲内は ok、範囲外は problems）、境界（0.0 と 0.5 は ok）、整数の受け入れ、bool と文字列の拒否、必須キー欠落、params の型違い、非 dict の結果の包み、params が変更されないこと、NaN の扱い、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_train_dropout_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の割合で ok が True になることを確かめる","境界 0.0 と 0.5 が ok になることを確かめる","範囲外の割合で problems が一件になることを確かめる","整数 0 は float の枠として受け入れ、整数 1 は範囲外として扱うことを確かめる","bool と文字列と None は ValueError になることを確かめる","rate が無い時は ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","NaN が範囲外として問題になることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_train_dropout_check as wire


class TestWireTrainDropoutCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の割合（0.1）は ok が True で problems が空になる
    def test_run_ok_for_rate_in_range(self):
        result = wire.run({"rate": 0.1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 0.0 は範囲内として ok になる
    def test_run_ok_at_lower_bound(self):
        self.assertTrue(wire.run({"rate": 0.0})["ok"])

    # 境界: 上限 0.5 は範囲内として ok になる
    def test_run_ok_at_upper_bound(self):
        self.assertTrue(wire.run({"rate": 0.5})["ok"])

    # 範囲外: 0.6 は問題が一件になり ok が False になる
    def test_run_problem_above_upper_bound(self):
        result = wire.run({"rate": 0.6})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 負の値は問題になる
    def test_run_problem_below_lower_bound(self):
        result = wire.run({"rate": -0.1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 整数の受け入れ: int の 0 は float の枠として受け入れ、ok になる
    def test_run_accepts_int_zero_for_float_slot(self):
        self.assertTrue(wire.run({"rate": 0})["ok"])

    # 整数の範囲外: int の 1 は受け入れた上で範囲外の問題になる
    def test_run_int_one_is_out_of_range(self):
        result = wire.run({"rate": 1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # NaN: 比較が偽になるため範囲外の問題として扱い、ok が False になる
    def test_run_nan_is_reported_as_problem(self):
        result = wire.run({"rate": math.nan})
        self.assertFalse(result["ok"])

    # 型違い: bool は数の型違いとして ValueError にする
    def test_run_bool_rate_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"rate": bad})

    # 型違い: 文字列や None は ValueError にする（neo の TypeError ではなく wire の ValueError）
    def test_run_non_numeric_rate_raises_value_error(self):
        for bad in ("0.1", None, [0.1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"rate": bad})

    # 必須キー（rate）が無い時は ValueError にする
    def test_run_missing_rate_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.1})

    # 省略: params を省略すると空の dict とみなされ、rate が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"rate": 0.1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda rate: True):
            out = wire.run({"rate": 0.1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"rate": 0.6}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_train_dropout_check_op")


if __name__ == "__main__":
    unittest.main()
