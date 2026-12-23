# wire_timeout_range_check の試験（unittest）。正常系（範囲内）、境界（0 は範囲外、3600 は範囲内、3601 は範囲外）、int と float の受け入れ、範囲外の問題、必須キー欠落、型違い（bool・文字列・None）、NaN と無限大、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_timeout_range_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の秒数で ok が True になることを確かめる","範囲外（0・負数・3601）で ok が False と problems の 1 件になることを確かめる","境界（3600 は範囲内、0 は範囲外）を確かめる","int と float の両方を受け入れることを確かめる","seconds が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・None）に ValueError になることを確かめる","NaN と無限大が neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_timeout_range_check as wire


class TestWireTimeoutRangeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内（float の 10.5 秒）なら ok が True で problems は空の dict を返す
    def test_run_returns_ok_within_range(self):
        result = wire.run({"seconds": 10.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限の 3600 秒は範囲内なので ok が True になる
    def test_run_upper_bound_is_ok(self):
        result = wire.run({"seconds": 3600})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限を 1 秒超えた 3601 秒は範囲外なので ok が False で問題が 1 件になる
    def test_run_just_above_upper_bound_is_problem(self):
        result = wire.run({"seconds": 3601})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 境界: 0 秒は範囲外（0 より大きいことが条件）なので ok が False になる
    def test_run_zero_is_problem(self):
        result = wire.run({"seconds": 0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 負数は ok が False で問題が 1 件になる
    def test_run_negative_is_problem(self):
        result = wire.run({"seconds": -5.0})
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["problems"],
            ["タイムアウトは 0 秒より大きく 3600 秒以下にしてください"],
        )

    # 正常系: int の 60 秒は float の引数として受け入れられ、範囲内なら ok が True になる
    def test_run_accepts_int_for_float_slot(self):
        result = wire.run({"seconds": 60})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 型違い: bool は数値として扱わないので ValueError にする（True は 1 だが拒否する）
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"seconds": bad})

    # 型違い: 文字列や None は ValueError にする
    def test_run_non_numeric_raises_value_error(self):
        for bad in ("10", None, [10]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"seconds": bad})

    # 必須キー（seconds）が無い時は ValueError にする。params 省略の時も同じ
    def test_run_missing_seconds_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 10})
        with self.assertRaises(ValueError):
            wire.run()

    # NaN と無限大は neo 側の ValueError がそのまま出る
    def test_run_nan_and_inf_raise_value_error(self):
        for bad in (float("nan"), math.inf, -math.inf):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"seconds": bad})

    # 余分なキーは関数の引数に無いので無視され、検査は seconds だけで行われる
    def test_run_ignores_extra_keys(self):
        result = wire.run({"seconds": 30, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"seconds": 10}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda seconds: True):
            out = wire.run({"seconds": 10})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"seconds": 3601, "extra": 1}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_timeout_range_check_op")


if __name__ == "__main__":
    unittest.main()
