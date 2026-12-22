# wire_eval_split_check の試験（unittest）。正常系（既定の割合・境界値の表示）、範囲外（下限未満・上限超え・NaN・無限大）、必須キー欠落、型違い（bool・文字列・int）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_eval_split_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の割合が ok と百分率の文字列になることを確かめる","境界値（0.01 と 0.5）が範囲内として扱われることを確かめる","範囲外の割合が ok False と問題の一覧になり、百分率が空文字になることを確かめる","NaN と無限大が問題として返ることを確かめる","必須キー（ratio）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・int）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_eval_split_check as wire


class TestWireEvalSplitCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 0.1 は範囲内で、ok True・問題なし・「10%」を返す
    def test_run_returns_percent_for_valid_ratio(self):
        result = wire.run({"ratio": 0.1})
        self.assertEqual(result, {"ok": True, "problems": [], "percent": "10%"})

    # 正常系: 小数第1位まで表示する（0.125 は 12.5% になる）
    def test_run_keeps_one_decimal_place(self):
        result = wire.run({"ratio": 0.125})
        self.assertEqual(result["percent"], "12.5%")
        self.assertTrue(result["ok"])

    # 境界: 下限 0.01 は範囲内として「1%」を返す
    def test_run_lower_bound_is_valid(self):
        result = wire.run({"ratio": 0.01})
        self.assertEqual(result, {"ok": True, "problems": [], "percent": "1%"})

    # 境界: 上限 0.5 は範囲内として「50%」を返す
    def test_run_upper_bound_is_valid(self):
        result = wire.run({"ratio": 0.5})
        self.assertEqual(result, {"ok": True, "problems": [], "percent": "50%"})

    # 範囲外: 下限未満は ok False にし、問題を一件入れ、百分率は空文字にする
    def test_run_below_lower_bound_is_problem(self):
        result = wire.run({"ratio": 0.009})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertEqual(result["percent"], "")

    # 範囲外: 上限を超える時は ok False にし、百分率は空文字にする
    def test_run_above_upper_bound_is_problem(self):
        result = wire.run({"ratio": 0.51})
        self.assertFalse(result["ok"])
        self.assertEqual(result["percent"], "")

    # 範囲外: NaN と無限大は有限な数でない問題として返る
    def test_run_non_finite_is_problem(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad=bad):
                result = wire.run({"ratio": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(result["percent"], "")

    # 必須キー（ratio）が無い時は ValueError にする
    def test_run_missing_ratio_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.1})

    # 省略: params を省略すると空の dict とみなされ、ratio が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（bool）は ValueError にする（bool は数値として扱わない）
    def test_run_bool_ratio_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"ratio": True})

    # 型が違う時（文字列）は ValueError にする
    def test_run_string_ratio_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"ratio": "0.1"})

    # 型が違う時（int）は float の型ヒントと合わないため ValueError にする
    def test_run_int_ratio_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"ratio": 1})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"ratio": 0.1}])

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
        params = {"ratio": 0.2}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_eval_split_check_op")


if __name__ == "__main__":
    unittest.main()
