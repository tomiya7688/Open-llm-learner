# wire_train_budget_check の試験（unittest）。正常系（範囲内）、境界（0.0 と 720.0）、範囲外（0.0 以下・720.0 超・NaN・無限大）、int の受け付け、省略・非 dict の params、必須キー欠落、型違い（文字列・None・bool）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_train_budget_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True になることを確かめる","0.0 と 720.0 の境界、範囲外の値で ok が False と problems の一件になることを確かめる","int の値を float の引数として受け付けることを確かめる","NaN と無限大は範囲外として記録されることを確かめる","hours が無い時と params を省略した時に ValueError になることを確かめる","型が違う時（文字列・None・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_train_budget_check as wire


class TestWireTrainBudgetCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の値なら ok が True で problems は空
    def test_run_returns_ok_for_valid_hours(self):
        result = wire.run({"hours": 24.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 整数の値は float の引数として受け付けられる
    def test_run_accepts_int_for_float_slot(self):
        result = wire.run({"hours": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限の 720.0 は範囲内（ok が True）
    def test_run_upper_bound_is_inclusive(self):
        result = wire.run({"hours": 720.0})
        self.assertTrue(result["ok"])

    # 境界: 下限の 0.0 は範囲外（0.0 より大きい必要がある）なので問題として記録される
    def test_run_lower_bound_zero_is_a_problem(self):
        result = wire.run({"hours": 0.0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 720.0 を超える値は問題が一件記録される
    def test_run_above_upper_bound_is_a_problem(self):
        result = wire.run({"hours": 720.5})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 負の値は問題が一件記録される
    def test_run_negative_hours_is_a_problem(self):
        result = wire.run({"hours": -1.0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: NaN は有限でないので問題として記録される（例外にはしない）
    def test_run_nan_is_a_problem(self):
        result = wire.run({"hours": math.nan})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 無限大は有限でないので問題として記録される
    def test_run_infinity_is_a_problem(self):
        for bad in (math.inf, -math.inf):
            with self.subTest(bad=bad):
                result = wire.run({"hours": bad})
                self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、hours が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（hours）が無い時は ValueError にする
    def test_run_missing_hours_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1.0})

    # 型が違う時（文字列・None・リスト）は ValueError にする
    def test_run_non_numeric_hours_raises_value_error(self):
        for bad in ("24", None, [24.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"hours": bad})

    # 型が違う時（bool）は数値として扱わず ValueError にする
    def test_run_bool_hours_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"hours": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([24.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda hours: True):
            out = wire.run({"hours": 1.0})
        self.assertEqual(out, {"result": True})

    # 余分なキーは無視され、hours だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"hours": 5.0, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"hours": 800.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_train_budget_check_op")


if __name__ == "__main__":
    unittest.main()
