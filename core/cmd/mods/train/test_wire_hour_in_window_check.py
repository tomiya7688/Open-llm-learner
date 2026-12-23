# wire_hour_in_window_check の試験（unittest）。正常系（時間帯の内外）、日をまたぐ時間帯、境界（開始時と終了時）、開始と終了が同じ時間帯、範囲外、必須キー欠落、型違い（bool・str・float）、params の型違い、非 bool の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_hour_in_window_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["時間帯の内側の時刻で True になることを確かめる","時間帯の外側の時刻で False になることを確かめる","日をまたぐ時間帯で、深夜側と朝側の両方が True になることを確かめる","開始時は含み、終了時は含まないことを確かめる","開始時と終了時が同じ時は False になることを確かめる","範囲外（0〜23 の外）の値が ValueError になることを確かめる","必須キー（hour・start_hour・end_hour）が無い時に ValueError になることを確かめる","型が違う時（bool・str・float）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_hour_in_window_check as wire


class TestWireHourInWindowCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 日をまたがない時間帯の内側なら result が True になる
    def test_run_inside_window_returns_true(self):
        result = wire.run({"hour": 10, "start_hour": 9, "end_hour": 17})
        self.assertEqual(result, {"result": True})

    # 正常系: 日をまたがない時間帯の外側なら result が False になる
    def test_run_outside_window_returns_false(self):
        result = wire.run({"hour": 20, "start_hour": 9, "end_hour": 17})
        self.assertEqual(result, {"result": False})

    # 境界: 開始時は時間帯に含み、終了時は含まない
    def test_run_start_included_end_excluded(self):
        self.assertEqual(
            wire.run({"hour": 9, "start_hour": 9, "end_hour": 17}), {"result": True}
        )
        self.assertEqual(
            wire.run({"hour": 17, "start_hour": 9, "end_hour": 17}), {"result": False}
        )

    # 日をまたぐ: 終了が開始より小さい時は、深夜側と朝側の両方が True になる
    def test_run_wrapping_window_both_sides(self):
        self.assertEqual(
            wire.run({"hour": 23, "start_hour": 22, "end_hour": 6}), {"result": True}
        )
        self.assertEqual(
            wire.run({"hour": 3, "start_hour": 22, "end_hour": 6}), {"result": True}
        )
        self.assertEqual(
            wire.run({"hour": 12, "start_hour": 22, "end_hour": 6}), {"result": False}
        )

    # 境界: 開始と終了が同じ時間帯は空なので、どの時刻も False になる
    def test_run_same_start_and_end_is_always_false(self):
        for hour in (0, 12, 23):
            with self.subTest(hour=hour):
                self.assertEqual(
                    wire.run({"hour": hour, "start_hour": 5, "end_hour": 5}),
                    {"result": False},
                )

    # 範囲外: 0〜23 の外の値は neo 側の ValueError になる
    def test_run_out_of_range_raises_value_error(self):
        cases = (
            {"hour": 24, "start_hour": 9, "end_hour": 17},
            {"hour": -1, "start_hour": 9, "end_hour": 17},
            {"hour": 10, "start_hour": 24, "end_hour": 17},
            {"hour": 10, "start_hour": 9, "end_hour": -1},
        )
        for params in cases:
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 省略: params を省略すると空の dict とみなされ、hour が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（hour・start_hour・end_hour）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        full = {"hour": 10, "start_hour": 9, "end_hour": 17}
        for key in ("hour", "start_hour", "end_hour"):
            with self.subTest(missing=key):
                params = {k: v for k, v in full.items() if k != key}
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型が違う時（bool・str・float）は ValueError にする（bool は int の型違いとして扱う）
    def test_run_wrong_types_raise_value_error(self):
        bad_values = (True, "10", 10.0, None)
        for bad in bad_values:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"hour": bad, "start_hour": 9, "end_hour": 17})
                with self.assertRaises(ValueError):
                    wire.run({"hour": 10, "start_hour": bad, "end_hour": 17})
                with self.assertRaises(ValueError):
                    wire.run({"hour": 10, "start_hour": 9, "end_hour": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([10, 9, 17])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda hour, start_hour, end_hour: True):
            out = wire.run({"hour": 10, "start_hour": 9, "end_hour": 17})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"hour": 10, "start_hour": 9, "end_hour": 17}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_hour_in_window_check_op")


if __name__ == "__main__":
    unittest.main()
