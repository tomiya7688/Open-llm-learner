# wire_timeout_check の試験（unittest）。正常系（範囲内・int の受け付け）、範囲外と非有限値（problems に入る）、必須キー欠落、型違い（文字列・bool）、params の型違い（list・None）、省略時、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_timeout_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の秒数で ok が True と problems の空を返すことを確かめる","int を float の引数として受け付けることを確かめる","範囲外・0 以下・NaN・無限大で ok が False と problems の一件を返すことを確かめる","必須キー（seconds）が無い時に ValueError になることを確かめる","型が違う時（文字列・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_timeout_check as wire


class TestWireTimeoutCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内（60 秒）の float は ok が True で problems が空になる
    def test_run_ok_for_float_in_range(self):
        result = wire.run({"seconds": 60.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 1 と上限 3600 は範囲内として ok が True になる
    def test_run_boundaries_are_ok(self):
        for value in (1, 3600, 1.0, 3600.0):
            with self.subTest(value=value):
                self.assertEqual(wire.run({"seconds": value}), {"ok": True, "problems": []})

    # 型: int は float の引数として受け付け、範囲内なら ok が True になる
    def test_run_accepts_int_for_float_slot(self):
        result = wire.run({"seconds": 120})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 範囲外: 0 以下や上限超えは例外にせず、ok が False と問題の一件を返す
    def test_run_out_of_range_reports_one_problem(self):
        for value in (0, -5, 3601):
            with self.subTest(value=value):
                result = wire.run({"seconds": value})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 非有限: NaN と無限大は ok が False になり、有限でない旨の問題を一件返す
    def test_run_non_finite_reports_problem(self):
        for value in (math.nan, math.inf, -math.inf):
            with self.subTest(value=value):
                result = wire.run({"seconds": value})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 型違い: bool は秒数として受け付けず ValueError にする
    def test_run_bool_raises_value_error(self):
        for value in (True, False):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    wire.run({"seconds": value})

    # 型違い: 文字列や None は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("60", None, [60]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"seconds": bad})

    # 必須キー（seconds）が無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 10})

    # 省略: params を省略すると空の dict とみなされ、seconds が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([60])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（_TARGET を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda seconds: 5):
            out = wire.run({"seconds": 10})
        self.assertEqual(out, {"result": 5})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"seconds": 30}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_timeout_check_op")


if __name__ == "__main__":
    unittest.main()
