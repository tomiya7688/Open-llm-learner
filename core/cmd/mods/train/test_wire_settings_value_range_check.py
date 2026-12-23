# wire_settings_value_range_check の試験（unittest）。正常系（範囲内・両端）、範囲外、矛盾（下限が上限より大きい・NaN）、必須キー欠落、型違い（int・bool・文字列）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_settings_value_range_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True になることを確かめる","両端ちょうどの値が ok になることを確かめる","範囲外の値で ok が False と問題の一覧になることを確かめる","下限が上限より大きい時と NaN の時に neo 側の ValueError になることを確かめる","必須キー（value・low・high）が無い時に ValueError になることを確かめる","型が違う時（int・bool・文字列・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_settings_value_range_check as wire


class TestWireSettingsValueRangeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 値が範囲内なら ok が True で problems が空になる
    def test_run_in_range_is_ok(self):
        result = wire.run({"value": 0.5, "low": 0.0, "high": 1.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限ちょうどと上限ちょうどは両端を含むので ok になる
    def test_run_inclusive_bounds_are_ok(self):
        for v in (0.0, 1.0):
            with self.subTest(value=v):
                result = wire.run({"value": v, "low": 0.0, "high": 1.0})
                self.assertTrue(result["ok"])

    # 範囲外: 上限を超えると ok が False になり「値が範囲外」が入る
    def test_run_above_high_is_not_ok(self):
        result = wire.run({"value": 1.5, "low": 0.0, "high": 1.0})
        self.assertEqual(result, {"ok": False, "problems": ["値が範囲外"]})

    # 範囲外: 下限を下回ると ok が False になる
    def test_run_below_low_is_not_ok(self):
        result = wire.run({"value": -0.1, "low": 0.0, "high": 1.0})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["値が範囲外"])

    # 矛盾: 下限が上限より大きい時は neo 側の ValueError がそのまま出る
    def test_run_low_greater_than_high_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"value": 0.5, "low": 1.0, "high": 0.0})

    # 矛盾: NaN を下限や上限に指定した時は neo 側の ValueError がそのまま出る
    def test_run_nan_bound_raises_value_error(self):
        nan = float("nan")
        with self.assertRaises(ValueError):
            wire.run({"value": 0.5, "low": nan, "high": 1.0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー: value・low・high のどれかが無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        full = {"value": 0.5, "low": 0.0, "high": 1.0}
        for key in ("value", "low", "high"):
            with self.subTest(missing=key):
                params = {k: v for k, v in full.items() if k != key}
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型違い: int は float の枠に合わないので ValueError にする
    def test_run_int_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"value": 1, "low": 0.0, "high": 1.0})

    # 型違い: bool は数値の枠として拒否し ValueError にする
    def test_run_bool_slot_raises_value_error(self):
        for key in ("value", "low", "high"):
            with self.subTest(slot=key):
                params = {"value": 0.5, "low": 0.0, "high": 1.0}
                params[key] = True
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型違い: 文字列や None は ValueError にする
    def test_run_non_float_raises_value_error(self):
        for bad in ("0.5", None, [0.5]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"value": bad, "low": 0.0, "high": 1.0})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0.5, 0.0, 1.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda value, low, high: True):
            out = wire.run({"value": 0.5, "low": 0.0, "high": 1.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"value": 2.0, "low": 0.0, "high": 1.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_settings_value_range_check_op")


if __name__ == "__main__":
    unittest.main()
