# wire_temperature_range_check の試験（unittest）。正常系（範囲内・境界）、範囲外（0.0 と 2.0 を超える値）、int の受け付け、bool と文字列などの型違い、必須キー欠落、非有限な値、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_temperature_range_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True になることを確かめる","境界 0.0 は範囲外、2.0 は範囲内になることを確かめる","範囲外の値で problems が「温度の範囲外」になることを確かめる","int を float の引数として受け付けることを確かめる","bool と文字列と None が型違いの ValueError になることを確かめる","temperature が無い時に ValueError になることを確かめる","NaN と無限大が neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_temperature_range_check as wire


class TestWireTemperatureRangeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の温度（1.0）は ok が True で problems が空になる
    def test_run_in_range_is_ok(self):
        result = wire.run({"temperature": 1.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限 2.0 は許容されるので ok が True になる
    def test_run_upper_boundary_is_ok(self):
        result = wire.run({"temperature": 2.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 0.0 は範囲外なので ok が False で「温度の範囲外」を含む
    def test_run_lower_boundary_is_out_of_range(self):
        result = wire.run({"temperature": 0.0})
        self.assertEqual(result, {"ok": False, "problems": ["温度の範囲外"]})

    # 範囲外: 上限を超える値（2.5）と負の値（-1.0）は ok が False になる
    def test_run_out_of_range_values(self):
        for value in (2.5, -1.0):
            with self.subTest(value=value):
                result = wire.run({"temperature": value})
                self.assertFalse(result["ok"])
                self.assertEqual(result["problems"], ["温度の範囲外"])

    # int の受け付け: float の引数に int（1）を渡しても ok になる
    def test_run_accepts_int_for_float_slot(self):
        result = wire.run({"temperature": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # int の境界: 整数の 2 は上限として ok、整数の 0 は下限として範囲外になる
    def test_run_int_boundaries(self):
        self.assertTrue(wire.run({"temperature": 2})["ok"])
        self.assertFalse(wire.run({"temperature": 0})["ok"])

    # 型違い: bool（True や False）は数値の型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"temperature": bad})

    # 型違い: 文字列・None・リストは ValueError にする
    def test_run_non_numeric_raises_value_error(self):
        for bad in ("1.0", None, [1.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"temperature": bad})

    # 必須キー（temperature）が無い時は ValueError にする
    def test_run_missing_temperature_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1.0})

    # 省略: params を省略すると空の dict とみなされ、temperature が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 非有限: NaN と無限大は neo 側の ValueError がそのまま出る
    def test_run_non_finite_raises_value_error(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"temperature": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"temperature": 1.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda temperature: True):
            out = wire.run({"temperature": 1.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"temperature": 0.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_temperature_range_check_op")


if __name__ == "__main__":
    unittest.main()
