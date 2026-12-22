# wire_eval_score_check の試験（unittest）。正常系（範囲内・境界値）、範囲外（問題あり・NaN）、必須キー欠落、型違い（文字列・bool・None）、int から float への変換、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_eval_score_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の点数で ok が True と problems が空になることを確かめる","0.0 と 100.0 の境界が範囲内になることを確かめる","範囲外の点数で problems に一件入ることを確かめる","NaN が範囲外として problems に入ることを確かめる","必須キー（score）が無い時に ValueError になることを確かめる","型が違う時（文字列・bool・None）に ValueError になることを確かめる","int が float に変換されて受け付けられることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_eval_score_check as wire


class TestWireEvalScoreCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の点数なら ok が True で problems が空の dict を返す
    def test_run_in_range_returns_ok(self):
        result = wire.run({"score": 75.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 0.0 と 100.0 は範囲内として ok になる
    def test_run_boundaries_are_ok(self):
        for value in (0.0, 100.0):
            with self.subTest(value=value):
                self.assertTrue(wire.run({"score": value})["ok"])

    # 範囲外: 100.0 を超えると ok が False で problems に一件入る
    def test_run_above_range_lists_one_problem(self):
        result = wire.run({"score": 100.5})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 負の点数は ok が False になる
    def test_run_negative_score_is_not_ok(self):
        result = wire.run({"score": -0.1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: NaN は比較が偽になるため範囲外として problems に入る
    def test_run_nan_is_reported_as_problem(self):
        result = wire.run({"score": math.nan})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # int は float の引数として受け付け、float に変換して検査する
    def test_run_int_is_accepted_for_float_slot(self):
        self.assertEqual(wire.run({"score": 50}), {"ok": True, "problems": []})

    # 必須キー（score）が無い時は ValueError にする
    def test_run_missing_score_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1.0})

    # 省略: params を省略すると空の dict とみなされ、score が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型違い: 文字列・None・リストは ValueError にする
    def test_run_non_numeric_score_raises_value_error(self):
        for bad in ("75.0", None, [75.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"score": bad})

    # 型違い: bool は数値の型違いとして ValueError にする（True を 1 と見なさない）
    def test_run_bool_score_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"score": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"score": 1.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda score: True):
            out = wire.run({"score": 10.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"score": 42}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_eval_score_check_op")


if __name__ == "__main__":
    unittest.main()
