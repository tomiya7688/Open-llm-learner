# wire_eval_seconds_check の試験（unittest）。正常系（範囲内・境界値）、範囲外（負数・上限超え・NaN）、int の受け付け、必須キー欠落、型違い（str・None・bool）、params の型違い（list・None）、省略、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_eval_seconds_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の秒数で ok が True になることを確かめる","範囲外（負数・上限超え・NaN）で ok が False と問題の一覧になることを確かめる","int を float として受け付けることを確かめる","bool を型違いとして ValueError にすることを確かめる","必須キー（seconds）が無い時に ValueError になることを確かめる","型が違う時（str・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_eval_seconds_check as wire


class TestWireEvalSecondsCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の秒数なら ok が True で problems が空の dict を返す
    def test_run_returns_ok_within_range(self):
        result = wire.run({"seconds": 12.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限の 0.0 と上限の 86400.0 は範囲内として ok が True になる
    def test_run_accepts_both_boundaries(self):
        for value in (0.0, 86400.0):
            with self.subTest(value=value):
                self.assertEqual(wire.run({"seconds": value}), {"ok": True, "problems": []})

    # 範囲外: 負の秒数は ok が False で問題が一件の一覧になる
    def test_run_negative_seconds_reports_problem(self):
        result = wire.run({"seconds": -0.5})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 上限（86400）を超える秒数は ok が False になる
    def test_run_above_max_reports_problem(self):
        result = wire.run({"seconds": 86400.5})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: NaN は比較が偽になるため ok が False になる
    def test_run_nan_reports_problem(self):
        result = wire.run({"seconds": float("nan")})
        self.assertFalse(result["ok"])

    # int は float として受け付け、範囲内なら ok が True になる
    def test_run_accepts_int_for_float_slot(self):
        self.assertEqual(wire.run({"seconds": 10}), {"ok": True, "problems": []})

    # 型違い: bool は int の部分型だが秒数としては ValueError にする
    def test_run_bool_seconds_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"seconds": bad})

    # 必須キー（seconds）が無い時は ValueError にする
    def test_run_missing_seconds_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1.0})

    # 省略: params を省略すると空の dict とみなされ、seconds が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型違い: 文字列・None・リストは float ではないので ValueError にする
    def test_run_non_numeric_seconds_raises_value_error(self):
        for bad in ("1.0", None, [1.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"seconds": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda seconds: True):
            out = wire.run({"seconds": 1.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない（int も float に変換した別の値として渡す）
    def test_run_does_not_modify_params(self):
        params = {"seconds": 3}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_eval_seconds_check_op")


if __name__ == "__main__":
    unittest.main()
