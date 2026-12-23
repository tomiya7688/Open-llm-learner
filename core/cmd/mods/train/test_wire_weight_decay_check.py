# wire_weight_decay_check の試験（unittest）。正常系（範囲内・境界）、範囲外（負・1 超過・NaN・無限大）、int の受け付け、bool と文字列などの型違い、必須キー欠落、params の型違い（省略・list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_weight_decay_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True と problems の空一覧になることを確かめる","境界値 0 と 1 が ok になることを確かめる","int の 0 と 1 が float の引数として受け付けられることを確かめる","負の値・1 を超える値・NaN・無限大が problems に入ることを確かめる","bool・文字列・None が ValueError になることを確かめる","value が無い時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_weight_decay_check as wire


class TestWireWeightDecayCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の値なら ok が True で problems は空の一覧になる
    def test_run_in_range_is_ok(self):
        result = wire.run({"value": 0.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 0 と 1 は両端を含むので ok になる
    def test_run_boundaries_are_ok(self):
        for v in (0.0, 1.0):
            with self.subTest(value=v):
                self.assertEqual(wire.run({"value": v}), {"ok": True, "problems": []})

    # int を float の引数として受け付ける（0 と 1 の int）
    def test_run_accepts_int_for_float_slot(self):
        for v in (0, 1):
            with self.subTest(value=v):
                self.assertTrue(wire.run({"value": v})["ok"])

    # 範囲外: 負の値は problems に「0 以上」の説明が入り ok が False になる
    def test_run_negative_value_reports_problem(self):
        result = wire.run({"value": -0.1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("0 以上", result["problems"][0])

    # 範囲外: 1 を超える値は problems に「1 以下」の説明が入る
    def test_run_above_one_reports_problem(self):
        result = wire.run({"value": 1.5})
        self.assertFalse(result["ok"])
        self.assertIn("1 以下", result["problems"][0])

    # 範囲外: NaN と無限大は有限でないとして problems に入る
    def test_run_non_finite_reports_problem(self):
        for v in (math.nan, math.inf, -math.inf):
            with self.subTest(value=v):
                result = wire.run({"value": v})
                self.assertFalse(result["ok"])
                self.assertIn("有限", result["problems"][0])

    # 型違い: bool（True・False）は数値として扱わず ValueError にする
    def test_run_bool_raises_value_error(self):
        for v in (True, False):
            with self.subTest(value=v):
                with self.assertRaises(ValueError):
                    wire.run({"value": v})

    # 型違い: 文字列・None・list は ValueError にする
    def test_run_non_numeric_raises_value_error(self):
        for v in ("0.5", None, [0.5]):
            with self.subTest(value=v):
                with self.assertRaises(ValueError):
                    wire.run({"value": v})

    # 必須キー（value）が無い時は ValueError にする
    def test_run_missing_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.5})

    # 省略: params を省略すると空の dict とみなされ、value が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0.5])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda value: True):
            out = wire.run({"value": 0.5})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"value": 1.5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_weight_decay_check_op")


if __name__ == "__main__":
    unittest.main()
