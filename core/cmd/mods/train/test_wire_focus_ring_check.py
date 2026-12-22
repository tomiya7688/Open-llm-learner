# wire_focus_ring_check の試験（unittest）。正常系（範囲内）、境界（1 と 4）、範囲外（0・5・負数）、必須キー欠落、型違い（文字列・小数・bool）、params の型違い（省略・None・list）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_focus_ring_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["幅が範囲内（1 から 4）の時に ok が True になることを確かめる","幅が範囲外（0・5・負数）の時に ok が False と問題の一行になることを確かめる","必須キー（width）が無い時に ValueError になることを確かめる","型が違う時（文字列・小数・bool）に ValueError になることを確かめる","params が省略された時は空の dict とみなし、width が無いので ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_focus_ring_check as wire


class TestWireFocusRingCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 幅 2 は範囲内なので ok が True で問題は空になる
    def test_run_ok_for_mid_width(self):
        result = wire.run({"width": 2})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 幅 1 は下限なので ok が True になる
    def test_run_ok_at_lower_bound(self):
        result = wire.run({"width": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 幅 4 は上限なので ok が True になる
    def test_run_ok_at_upper_bound(self):
        result = wire.run({"width": 4})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 幅 0 は下限より小さいので ok が False と問題の一行になる
    def test_run_not_ok_below_lower_bound(self):
        result = wire.run({"width": 0})
        self.assertEqual(result, {"ok": False, "problems": ["フォーカス枠の幅が範囲外"]})

    # 範囲外: 幅 5 は上限より大きいので ok が False になる
    def test_run_not_ok_above_upper_bound(self):
        result = wire.run({"width": 5})
        self.assertEqual(result, {"ok": False, "problems": ["フォーカス枠の幅が範囲外"]})

    # 範囲外: 負の幅も ok が False になる
    def test_run_not_ok_for_negative_width(self):
        result = wire.run({"width": -3})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 省略: params を省略すると空の dict とみなされ、width が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（width）が無い時は ValueError にする
    def test_run_missing_width_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 2})

    # 型が違う時（文字列・小数・None）は ValueError にする
    def test_run_non_int_width_raises_value_error(self):
        for bad in ("2", 2.0, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"width": bad})

    # bool は整数の型違いとして ValueError にする（True を 1 とみなさない）
    def test_run_bool_width_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"width": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"width": 2}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda width: True):
            out = wire.run({"width": 2})
        self.assertEqual(out, {"result": True})

    # 戻り値が dict の時はそのまま返す（包まない）
    def test_run_passes_dict_result_through(self):
        with mock.patch.object(wire, "_TARGET", lambda width: {"ok": True, "problems": []}):
            out = wire.run({"width": 2})
        self.assertEqual(out, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"width": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_focus_ring_check_op")


if __name__ == "__main__":
    unittest.main()
