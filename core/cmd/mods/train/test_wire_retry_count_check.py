# wire_retry_count_check の試験（unittest）。正常系（範囲内）、境界（0 と 10）、範囲外（ok が False と問題の説明）、必須キー欠落、型違い（文字列・小数・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_retry_count_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True と問題なしになることを確かめる","下限 0 と上限 10 が範囲内として通ることを確かめる","範囲外の値で ok が False と問題の説明が1件になることを確かめる","必須キー（count）が無い時に ValueError になることを確かめる","型が違う時（文字列・小数・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_retry_count_check as wire


class TestWireRetryCountCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内（5）なら ok が True で problems が空の dict を返す
    def test_run_in_range_is_ok(self):
        result = wire.run({"count": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 0 は範囲内として ok が True になる
    def test_run_lower_bound_is_ok(self):
        self.assertEqual(wire.run({"count": 0}), {"ok": True, "problems": []})

    # 境界: 上限 10 は範囲内として ok が True になる
    def test_run_upper_bound_is_ok(self):
        self.assertEqual(wire.run({"count": 10}), {"ok": True, "problems": []})

    # 範囲外: 上限を超える 11 は ok が False で問題の説明が1件になる
    def test_run_above_upper_bound_reports_problem(self):
        result = wire.run({"count": 11})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 下限未満の -1 は ok が False で問題の説明が1件になる
    def test_run_below_lower_bound_reports_problem(self):
        result = wire.run({"count": -1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 問題の説明には指定された値が含まれる
    def test_run_problem_text_contains_given_value(self):
        result = wire.run({"count": 42})
        self.assertIn("42", result["problems"][0])

    # 省略: params を省略すると空の dict とみなされ、count が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（count）が無い時は ValueError にする
    def test_run_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 3})

    # 型が違う時（文字列・小数・None）は ValueError にする
    def test_run_non_int_count_raises_value_error(self):
        for bad in ("3", 1.0, None, [1]):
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
            wire.run([{"count": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda count: True):
            out = wire.run({"count": 1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"count": 11, "extra": "x"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_retry_count_check_op")


if __name__ == "__main__":
    unittest.main()
