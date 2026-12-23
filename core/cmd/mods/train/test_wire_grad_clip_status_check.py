# wire_grad_clip_status_check の試験（unittest）。正常系（クリップ非発動・発動）、境界（norm と limit が同じ値）、整数の受け入れ、範囲外（負・無限大・NaN・limit が正でない）、必須キー欠落、型違い（bool・文字列）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_grad_clip_status_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["ノルムが上限以下の時に ok が True で problems が空になることを確かめる","ノルムが上限を超える時に ok が False で「クリップ発動」になることを確かめる","ノルムと上限が同じ時はクリップ発動しないことを確かめる","整数の値を float として受け入れることを確かめる","ノルムが負・無限大・NaN の時に ValueError になることを確かめる","上限が正でない時に ValueError になることを確かめる","必須キー（norm・limit）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_grad_clip_status_check as wire


class TestWireGradClipStatusCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: ノルムが上限より小さければクリップは発動せず、ok が True になる
    def test_run_ok_when_norm_below_limit(self):
        result = wire.run({"norm": 0.5, "limit": 1.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: ノルムが上限を超えればクリップ発動として ok が False になる
    def test_run_reports_clip_when_norm_above_limit(self):
        result = wire.run({"norm": 2.0, "limit": 1.0})
        self.assertEqual(result, {"ok": False, "problems": ["クリップ発動"]})

    # 境界: ノルムと上限が同じ値の時は超えていないのでクリップ発動としない
    def test_run_norm_equal_limit_is_not_clipped(self):
        result = wire.run({"norm": 1.0, "limit": 1.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: ノルムが 0 の時は問題なしになる
    def test_run_zero_norm_is_ok(self):
        result = wire.run({"norm": 0.0, "limit": 1.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 整数の値（int）は float の引数として受け入れられる
    def test_run_accepts_int_values(self):
        result = wire.run({"norm": 3, "limit": 2})
        self.assertEqual(result, {"ok": False, "problems": ["クリップ発動"]})

    # 範囲外: ノルムが負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_norm_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"norm": -0.1, "limit": 1.0})

    # 範囲外: ノルムが無限大や NaN の時は ValueError にする
    def test_run_non_finite_norm_raises_value_error(self):
        for bad in (math.inf, -math.inf, math.nan):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"norm": bad, "limit": 1.0})

    # 範囲外: 上限が 0 や負の時は ValueError にする
    def test_run_non_positive_limit_raises_value_error(self):
        for bad in (0.0, -1.0):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"norm": 1.0, "limit": bad})

    # 範囲外: 上限が無限大の時は ValueError にする
    def test_run_infinite_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"norm": 1.0, "limit": math.inf})

    # 省略: params を省略すると空の dict とみなされ、norm が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（norm）が無い時は ValueError にする
    def test_run_missing_norm_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 1.0})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"norm": 1.0})

    # 型が違う時（bool・文字列・None）は ValueError にする
    def test_run_wrong_types_raise_value_error(self):
        for bad in (True, "1.0", None, [1.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"norm": bad, "limit": 1.0})
                with self.assertRaises(ValueError):
                    wire.run({"norm": 1.0, "limit": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1.0, 1.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda norm, limit: True):
            out = wire.run({"norm": 1.0, "limit": 1.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"norm": 2.0, "limit": 1.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_grad_clip_status_check_op")


if __name__ == "__main__":
    unittest.main()
