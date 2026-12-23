# wire_lr_warn_check の試験（unittest）。正常系（1e-2 以下は ok、超えたら警告）、境界（1e-2 ちょうど・int 入力）、範囲外（0 以下・NaN・無限大）、必須キー欠落、型違い（str・None・bool）、params の型違い（list・None）、省略時の挙動、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_lr_warn_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["lr が 1e-2 以下の時に ok が True で problems が空になることを確かめる","lr が 1e-2 を超える時に ok が False と「学習率が大きい」になることを確かめる","lr が 1e-2 ちょうどの時に ok になることを確かめる（境界）","int の lr（1）を受け入れ、警告を返すことを確かめる","lr が 0 以下・NaN・無限大の時に ValueError になることを確かめる","必須キー（lr）が無い時に ValueError になることを確かめる","型が違う時（str・None・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると lr が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_lr_warn_check as wire


class TestWireLrWarnCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: lr が 1e-2 より小さい時は ok が True で問題が空になる
    def test_run_ok_when_lr_small(self):
        result = wire.run({"lr": 1e-3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: lr が 1e-2 ちょうどの時も ok が True になる
    def test_run_ok_at_upper_boundary(self):
        result = wire.run({"lr": 1e-2})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: lr が 1e-2 を超える時は ok が False と「学習率が大きい」を返す
    def test_run_warns_when_lr_large(self):
        result = wire.run({"lr": 0.1})
        self.assertEqual(result, {"ok": False, "problems": ["学習率が大きい"]})

    # 境界: 1e-2 のすぐ上の値も警告になる
    def test_run_warns_just_above_boundary(self):
        result = wire.run({"lr": 1.0001e-2})
        self.assertFalse(result["ok"])

    # int（1）も float の引数として受け入れ、警告を返す
    def test_run_accepts_int_lr(self):
        result = wire.run({"lr": 1})
        self.assertEqual(result, {"ok": False, "problems": ["学習率が大きい"]})

    # 範囲外: 0 と負の値は neo 側の ValueError がそのまま出る
    def test_run_non_positive_lr_raises_value_error(self):
        for bad in (0, 0.0, -1e-3):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"lr": bad})

    # 範囲外: NaN と無限大は neo 側の ValueError がそのまま出る
    def test_run_non_finite_lr_raises_value_error(self):
        for bad in (math.nan, math.inf, -math.inf):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"lr": bad})

    # 必須キー（lr）が無い時は ValueError にする
    def test_run_missing_lr_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.001})

    # 省略: params を省略すると空の dict とみなされ、lr が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（str・None・bool）は ValueError にする（bool は int の部分型だが数値の引数としては型違い）
    def test_run_wrong_type_lr_raises_value_error(self):
        for bad in ("0.001", None, True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"lr": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"lr": 0.001}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda lr: True):
            out = wire.run({"lr": 0.001})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"lr": 0.1}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_lr_warn_check_op")


if __name__ == "__main__":
    unittest.main()
