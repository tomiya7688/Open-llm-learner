# wire_temp_limit_check の試験（unittest）。正常系（上限内・過熱）、境界（上限ちょうど）、int の受け付け、必須キー欠落、型違い（bool・文字列・None）、有限でない値、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_temp_limit_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["温度が上限内の時に ok が True で problems が空になることを確かめる","温度が上限を超える時に「過熱」が一件入り ok が False になることを確かめる","温度が上限ちょうどの時は過熱にならないことを確かめる","float の引数に int を渡しても受け付けることを確かめる","必須キー（temp・limit）が無い時と params を省略した時に ValueError になることを確かめる","型が違う時（bool・文字列・None）に ValueError になることを確かめる","NaN や無限大を neo 側の ValueError で拒否することを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_temp_limit_check as wire


class TestWireTempLimitCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 温度が上限より低ければ ok が True で problems が空になる
    def test_run_ok_when_below_limit(self):
        result = wire.run({"temp": 30.5, "limit": 50.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 温度が上限を超えると「過熱」が一件入り ok が False になる
    def test_run_overheated_when_above_limit(self):
        result = wire.run({"temp": 60.0, "limit": 50.0})
        self.assertEqual(result, {"ok": False, "problems": ["過熱"]})

    # 境界: 温度が上限ちょうどの時は過熱にならない
    def test_run_not_overheated_at_limit(self):
        result = wire.run({"temp": 50.0, "limit": 50.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: int の温度と上限（float の引数）は受け付けて判定する
    def test_run_accepts_int_for_float_slots(self):
        self.assertEqual(wire.run({"temp": 60, "limit": 50}), {"ok": False, "problems": ["過熱"]})
        self.assertEqual(wire.run({"temp": 10, "limit": 50}), {"ok": True, "problems": []})

    # 境界: 負の温度や 0 も数値として扱う
    def test_run_accepts_negative_and_zero(self):
        self.assertEqual(wire.run({"temp": -20.0, "limit": 0.0}), {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、temp が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（temp）が無い時は ValueError にする
    def test_run_missing_temp_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 50.0})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"temp": 50.0})

    # 型が違う時（bool）は、数値の引数として ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"temp": True, "limit": 50.0})
        with self.assertRaises(ValueError):
            wire.run({"temp": 50.0, "limit": False})

    # 型が違う時（文字列や None）は ValueError にする
    def test_run_non_numeric_raises_value_error(self):
        for bad in ("60", None, [60.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"temp": bad, "limit": 50.0})
                with self.assertRaises(ValueError):
                    wire.run({"temp": 50.0, "limit": bad})

    # 有限でない値（NaN や無限大）は neo 側の ValueError がそのまま出る
    def test_run_non_finite_raises_value_error(self):
        for bad in (math.nan, math.inf, -math.inf):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"temp": bad, "limit": 50.0})
                with self.assertRaises(ValueError):
                    wire.run({"temp": 50.0, "limit": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"temp": 50.0, "limit": 50.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda temp, limit: True):
            out = wire.run({"temp": 1.0, "limit": 2.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"temp": 60.0, "limit": 50.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_temp_limit_check_op")


if __name__ == "__main__":
    unittest.main()
