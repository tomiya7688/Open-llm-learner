# wire_learning_rate_check の試験（unittest）。正常系（範囲内）、境界（下限・上限ちょうど）、範囲外（下限未満・上限超え）、NaN と無限大、int の受け付け、bool と型違いの拒否、必須キー欠落、params の型違い（省略・None・list）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_learning_rate_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True・problems が空・text が '.2e' 形式になることを確かめる","下限 1e-7 と上限 1.0 ちょうどが境界として ok になることを確かめる","下限未満と上限超えで problems に理由が入ることを確かめる","NaN と無限大が ok にならず、text が空文字になることを確かめる","int を float の引数として受け付けることを確かめる","bool・文字列・None の値を ValueError にすることを確かめる","必須キー（value）が無い時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_learning_rate_check as wire


class TestWireLearningRateCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の学習率は ok が True、problems が空、text が '.2e' 形式になる
    def test_run_in_range_is_ok(self):
        result = wire.run({"value": 1e-4})
        self.assertEqual(result, {"ok": True, "problems": [], "text": "1.00e-04"})

    # 境界: 下限 1e-7 ちょうどは許される
    def test_run_lower_bound_is_ok(self):
        result = wire.run({"value": 1e-7})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 境界: 上限 1.0 ちょうどは許される
    def test_run_upper_bound_is_ok(self):
        result = wire.run({"value": 1.0})
        self.assertTrue(result["ok"])
        self.assertEqual(result["text"], "1.00e+00")

    # 範囲外: 下限 1e-7 未満は問題として返し、ok は False になる
    def test_run_below_lower_bound_reports_problem(self):
        result = wire.run({"value": 1e-8})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("1e-7 以上", result["problems"][0])

    # 範囲外: 上限 1.0 を超えると問題として返す
    def test_run_above_upper_bound_reports_problem(self):
        result = wire.run({"value": 2.5})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("1.0 以下", result["problems"][0])

    # 範囲外: NaN は有限でないので問題にし、text は空文字になる
    def test_run_nan_reports_problem_with_empty_text(self):
        result = wire.run({"value": float("nan")})
        self.assertFalse(result["ok"])
        self.assertEqual(result["text"], "")
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 無限大も有限でないので問題にし、text は空文字になる
    def test_run_infinity_reports_problem_with_empty_text(self):
        for bad in (float("inf"), float("-inf")):
            with self.subTest(bad=bad):
                result = wire.run({"value": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(result["text"], "")

    # 型: float の引数に int を渡すと受け付けられ、範囲内なら ok になる
    def test_run_accepts_int_for_float_slot(self):
        result = wire.run({"value": 1})
        self.assertTrue(result["ok"])
        self.assertEqual(result["text"], "1.00e+00")

    # 型: bool は数値として扱わず ValueError にする（True は int の一種だが拒否する）
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"value": bad})

    # 型: 数値でない値（文字列・None・リスト）は ValueError にする
    def test_run_non_numeric_raises_value_error(self):
        for bad in ("0.001", None, [0.001]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"value": bad})

    # 必須キー（value）が無い時は ValueError にする
    def test_run_missing_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.001})

    # 省略: params を省略すると空の dict とみなされ、value が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0.001])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda value: True):
            out = wire.run({"value": 0.001})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"value": 0.001}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_learning_rate_check_op")


if __name__ == "__main__":
    unittest.main()
