# wire_idle_percent_check の試験（unittest）。正常系（範囲内・境界値）、範囲外（ok が False）、必須キー欠落、型違い（bool・str・float・None）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_idle_percent_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内（0 と 90 を含む）の時に ok が True で問題が空になることを確かめる","範囲外（-1 と 91）の時に ok が False で問題が一件になることを確かめる","必須キー（percent）が無い時に ValueError になることを確かめる","型が違う時（bool・str・float・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","省略された時に空の dict とみなされ、percent 欠落で ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_idle_percent_check as wire


class TestWireIdlePercentCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の 50 なら ok が True で問題が空になる
    def test_run_in_range_returns_ok(self):
        result = wire.run({"percent": 50})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 0 は範囲内として ok が True になる
    def test_run_lower_bound_is_ok(self):
        self.assertEqual(wire.run({"percent": 0}), {"ok": True, "problems": []})

    # 境界: 上限 90 は範囲内として ok が True になる
    def test_run_upper_bound_is_ok(self):
        self.assertEqual(wire.run({"percent": 90}), {"ok": True, "problems": []})

    # 範囲外: 下限の一つ下 -1 は ok が False で問題が一件になる
    def test_run_below_range_reports_problem(self):
        result = wire.run({"percent": -1})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["余力の割合が範囲外"])

    # 範囲外: 上限の一つ上 91 は ok が False で問題が一件になる
    def test_run_above_range_reports_problem(self):
        result = wire.run({"percent": 91})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 必須キー（percent）が無い時は ValueError にする
    def test_run_missing_percent_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 10})

    # 省略: params を省略すると空の dict とみなされ、percent が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（bool）は ValueError にする（bool は整数として扱わない）
    def test_run_bool_percent_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"percent": bad})

    # 型が違う時（str・float・None）は ValueError にする
    def test_run_wrong_type_percent_raises_value_error(self):
        for bad in ("50", 50.5, None, [50]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"percent": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"percent": 10}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda percent: True):
            out = wire.run({"percent": 10})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"percent": 40}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_idle_percent_check_op")


if __name__ == "__main__":
    unittest.main()
