# wire_dropout_check の試験（unittest）。正常系（範囲内・境界 0 と 0.5）、範囲外（負・0.5 超・NaN・無限大）、必須キー欠落、型違い（文字列・None・bool）、int の受け付け、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_dropout_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True になることを確かめる","境界の 0 と 0.5 が許されることを確かめる","範囲外（負、0.5 超、NaN、無限大）で problems が一件になることを確かめる","必須キー（value）が無い時に ValueError になることを確かめる","型が違う時（文字列、None、bool）に ValueError になることを確かめる","int を float の引数として受け付けることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_dropout_check as wire


class TestWireDropoutCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の値（0.1）なら ok が True で problems は空
    def test_run_in_range_is_ok(self):
        result = wire.run({"value": 0.1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 0 は範囲内として許す
    def test_run_zero_is_ok(self):
        self.assertEqual(wire.run({"value": 0.0}), {"ok": True, "problems": []})

    # 境界: 0.5 ちょうどは範囲内として許す
    def test_run_half_is_ok(self):
        self.assertEqual(wire.run({"value": 0.5}), {"ok": True, "problems": []})

    # 範囲外: 負の値は problems に一件入り、ok が False になる
    def test_run_negative_reports_one_problem(self):
        result = wire.run({"value": -0.1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 0.5 を超える値は problems に一件入り、ok が False になる
    def test_run_above_half_reports_one_problem(self):
        result = wire.run({"value": 0.6})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: NaN と無限大は有限でないため問題として返す
    def test_run_non_finite_reports_problem(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad=bad):
                result = wire.run({"value": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # int の値は float の引数として受け付け、範囲内なら ok が True になる
    def test_run_int_value_is_accepted(self):
        self.assertEqual(wire.run({"value": 0}), {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、value が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（value）が無い時は ValueError にする
    def test_run_missing_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.1})

    # 型が違う時（文字列、None、リスト）は ValueError にする
    def test_run_non_numeric_value_raises_value_error(self):
        for bad in ("0.1", None, [0.1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"value": bad})

    # bool は数値の引数として型違いにし、ValueError にする
    def test_run_bool_value_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"value": bad})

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
        with mock.patch.object(wire, "_TARGET", lambda value: True):
            out = wire.run({"value": 0.1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"value": 0.7}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_dropout_check_op")


if __name__ == "__main__":
    unittest.main()
