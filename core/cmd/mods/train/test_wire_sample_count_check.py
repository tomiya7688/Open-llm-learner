# wire_sample_count_check の試験（unittest）。正常系（範囲内・両端）、範囲外（下限未満・上限超過）、必須キー欠落、型違い（文字列・小数・bool）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_sample_count_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True と problems の空を返すことを確かめる","両端（1 と 10000000）が範囲内として扱われることを確かめる","下限未満と上限超過で problems に一件の問題文が入ることを確かめる","必須キー（count）が無い時に ValueError になることを確かめる","型が違う時（文字列・小数・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_sample_count_check as wire


class TestWireSampleCountCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の値なら ok が True で problems が空になる
    def test_run_returns_ok_for_in_range_count(self):
        result = wire.run({"count": 500})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限の 1 は範囲内として ok が True になる
    def test_run_accepts_lower_bound(self):
        result = wire.run({"count": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限の 10000000 は範囲内として ok が True になる
    def test_run_accepts_upper_bound(self):
        result = wire.run({"count": 10_000_000})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 下限未満（0）は問題が一件の ok False になる
    def test_run_reports_problem_below_lower_bound(self):
        result = wire.run({"count": 0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 上限超過は問題が一件の ok False になり、問題文に指定値が入る
    def test_run_reports_problem_above_upper_bound(self):
        result = wire.run({"count": 10_000_001})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("10,000,001", result["problems"][0])

    # 範囲外: 負の値も問題として記録され、例外にはならない
    def test_run_negative_count_is_problem_not_exception(self):
        result = wire.run({"count": -5})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 省略: params を省略すると空の dict とみなされ、count が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（count）が無い時は ValueError にする
    def test_run_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1})

    # 型が違う時（文字列・小数・None）は ValueError にする
    def test_run_non_int_count_raises_value_error(self):
        for bad in ("10", 1.5, None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad})

    # 型が違う時（bool）は整数の型違いとして ValueError にする
    def test_run_bool_count_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([10])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda count: "ok"):
            out = wire.run({"count": 1})
        self.assertEqual(out, {"result": "ok"})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"count": 0, "extra": "x"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_sample_count_check_op")


if __name__ == "__main__":
    unittest.main()
