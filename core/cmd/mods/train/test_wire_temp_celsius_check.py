# wire_temp_celsius_check の試験（unittest）。正常系（通常・注意・危険の段階）、境界（-50.0・150.0・70.0・85.0）、範囲外（上下の超過・NaN・無限大）、int の受け入れ、bool と文字列と None の型違い、必須キー欠落、省略時と非 dict の params、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_temp_celsius_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["通常の温度で level が 正常 になることを確かめる","70.0 で 注意、85.0 で 危険 になることを確かめる","範囲の両端 -50.0 と 150.0 が ok になることを確かめる","範囲外・NaN・無限大が ok False と problems 一件になることを確かめる","int を float の引数として受け入れることを確かめる","bool・文字列・None の時に ValueError になることを確かめる","temp_c が無い時と省略時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_temp_celsius_check as wire


class TestWireTempCelsiusCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・型違いと OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 25.0 度は正常で、ok が True・problems が空・level が 正常 になる
    def test_run_normal_level(self):
        result = wire.run({"temp_c": 25.0})
        self.assertEqual(result, {"ok": True, "problems": [], "level": "正常"})

    # 境界: 70.0 度は注意の開始で、level が 注意 になる
    def test_run_caution_starts_at_70(self):
        self.assertEqual(wire.run({"temp_c": 70.0})["level"], "注意")

    # 境界: 69.9 度はまだ正常になる
    def test_run_just_below_caution_is_normal(self):
        self.assertEqual(wire.run({"temp_c": 69.9})["level"], "正常")

    # 境界: 85.0 度は危険の開始で、level が 危険 になる
    def test_run_danger_starts_at_85(self):
        self.assertEqual(wire.run({"temp_c": 85.0})["level"], "危険")

    # 境界: 範囲の両端 -50.0 と 150.0 は範囲内として ok が True になる
    def test_run_range_endpoints_are_ok(self):
        for value in (-50.0, 150.0):
            with self.subTest(value=value):
                self.assertTrue(wire.run({"temp_c": value})["ok"])

    # 範囲外: 150.5 や -50.1 は ok が False で、problems が一件になり level は空文字になる
    def test_run_out_of_range_is_reported_in_problems(self):
        for value in (150.5, -50.1):
            with self.subTest(value=value):
                result = wire.run({"temp_c": value})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)
                self.assertEqual(result["level"], "")

    # 範囲外: NaN と無限大は有限な数値ではないので ok が False になる
    def test_run_non_finite_is_reported_in_problems(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                result = wire.run({"temp_c": value})
                self.assertFalse(result["ok"])
                self.assertEqual(result["level"], "")

    # 受け入れ: float の引数に int を渡すと受け入れられ、25 は正常になる
    def test_run_accepts_int_for_float_slot(self):
        result = wire.run({"temp_c": 25})
        self.assertEqual(result, {"ok": True, "problems": [], "level": "正常"})

    # 型違い: bool は数値として扱わず、ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"temp_c": bad})

    # 型違い: 文字列・None・リストは ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("25", None, [25.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"temp_c": bad})

    # 必須キー（temp_c）が無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 25.0})

    # 省略: params を省略すると空の dict とみなされ、temp_c が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([25.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda temp_c: 1.5):
            out = wire.run({"temp_c": 25.0})
        self.assertEqual(out, {"result": 1.5})

    # 余分なキーは無視され、関数の引数として渡されない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"temp_c": 25.0, "extra": "x"})
        self.assertEqual(result["level"], "正常")

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"temp_c": 90.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_temp_celsius_check_op")


if __name__ == "__main__":
    unittest.main()
