# wire_holdout_ratio_check の試験（unittest）。省略時の扱い、範囲内・境界・範囲外の結果、int の受け入れ、bool と文字列・None の型違い、必須キー欠落、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_holdout_ratio_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内（0.1）の時に ok が True で問題が空になることを確かめる","境界（0.05 と 0.3）が ok になることを確かめる","範囲外（0.5、0.01）の時に ok が False で問題が一件あることを確かめる","int（1）を float の欄として受け入れることを確かめる","bool を ValueError にすることを確かめる","文字列・None の時に ValueError になることを確かめる","ratio が無い時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","NaN を範囲外として problems に記録し、例外にしないことを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_holdout_ratio_check as wire


class TestWireHoldoutRatioCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内（0.1）なら ok が True で問題が空の dict を返す
    def test_run_in_range_is_ok(self):
        result = wire.run({"ratio": 0.1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 0.05 と上限 0.3 はどちらも ok になる
    def test_run_boundaries_are_ok(self):
        for value in (0.05, 0.3):
            with self.subTest(value=value):
                self.assertEqual(wire.run({"ratio": value}), {"ok": True, "problems": []})

    # 範囲外: 上限を超える 0.5 は ok が False で問題が一件になる
    def test_run_above_range_lists_problem(self):
        result = wire.run({"ratio": 0.5})
        self.assertEqual(result, {"ok": False, "problems": ["検証の割合が範囲外"]})

    # 範囲外: 下限を下回る 0.01 は ok が False で問題が一件になる
    def test_run_below_range_lists_problem(self):
        result = wire.run({"ratio": 0.01})
        self.assertEqual(result, {"ok": False, "problems": ["検証の割合が範囲外"]})

    # int の受け入れ: float の欄に int の 1 を渡すと TypeError ではなく範囲外の結果になる
    def test_run_accepts_int_for_float_slot(self):
        result = wire.run({"ratio": 1})
        self.assertEqual(result, {"ok": False, "problems": ["検証の割合が範囲外"]})

    # NaN: 有限でない値は例外にせず、範囲外として problems に記録する
    def test_run_nan_is_recorded_as_problem(self):
        result = wire.run({"ratio": math.nan})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["検証の割合が範囲外"])

    # 型違い: bool（True / False）は数値として扱わず ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"ratio": bad})

    # 型違い: 文字列・None は ValueError にする
    def test_run_non_numeric_raises_value_error(self):
        for bad in ("0.1", None, [0.1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"ratio": bad})

    # 必須キー（ratio）が無い時は ValueError にする
    def test_run_missing_ratio_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.1})

    # 省略: params を省略すると空の dict とみなされ、ratio が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0.1])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda ratio: True):
            out = wire.run({"ratio": 0.1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"ratio": 0.5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_holdout_ratio_check_op")


if __name__ == "__main__":
    unittest.main()
