# wire_temp_check の試験（unittest）。正常系（基準未満・基準以上）、境界（84.9 と 85）、整数の受け付け、params の省略と型違い、必須キー欠落、数値の型違い（bool・文字列・None・list）、NaN と無限大、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_temp_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["基準未満の温度で ok が True になることを確かめる","基準の 85 で ok が False と「高温」の問題になることを確かめる","基準直下の 84.9 で ok が True になることを確かめる","整数の温度（20）を受け付けることを確かめる","params を省略すると celsius が無いので ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","celsius キーが無い時に ValueError になることを確かめる","celsius が bool・文字列・None・list の時に ValueError になることを確かめる","NaN と無限大を neo 側の ValueError で拒否することを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_temp_check as wire


class TestWireTempCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 基準未満（20℃）なら ok が True で problems が空になる
    def test_run_ok_below_threshold(self):
        result = wire.run({"celsius": 20.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 基準の 85℃ ちょうどは高温とみなし、ok が False で「高温」の問題になる
    def test_run_flags_high_temp_at_threshold(self):
        result = wire.run({"celsius": 85.0})
        self.assertEqual(result, {"ok": False, "problems": ["高温"]})

    # 境界: 基準直下（84.9℃）は ok が True のままになる
    def test_run_ok_just_below_threshold(self):
        result = wire.run({"celsius": 84.9})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 基準を超える温度（120℃）も高温の問題を一件返す
    def test_run_flags_well_above_threshold(self):
        result = wire.run({"celsius": 120.0})
        self.assertEqual(result, {"ok": False, "problems": ["高温"]})

    # 型: 整数の温度（20）は float の引数として受け付ける
    def test_run_accepts_int_for_float_slot(self):
        result = wire.run({"celsius": 20})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 型: 整数の基準温度（85）も高温として判定する
    def test_run_int_at_threshold_is_high(self):
        result = wire.run({"celsius": 85})
        self.assertEqual(result, {"ok": False, "problems": ["高温"]})

    # 省略: params を省略すると空の dict とみなされ、celsius が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（celsius）が無い時は ValueError にする
    def test_run_missing_celsius_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 20.0})

    # 型違い: celsius が bool の時は数値の型違いとして ValueError にする
    def test_run_bool_celsius_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"celsius": bad})

    # 型違い: celsius が文字列・None・list の時は ValueError にする
    def test_run_non_numeric_celsius_raises_value_error(self):
        for bad in ("20", None, [20.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"celsius": bad})

    # 非有限: NaN と無限大は neo 側の ValueError で拒否する
    def test_run_non_finite_celsius_raises_value_error(self):
        for bad in (math.nan, math.inf, -math.inf):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"celsius": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"celsius": 20.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda celsius: True):
            out = wire.run({"celsius": 20.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"celsius": 85}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_temp_check_op")


if __name__ == "__main__":
    unittest.main()
