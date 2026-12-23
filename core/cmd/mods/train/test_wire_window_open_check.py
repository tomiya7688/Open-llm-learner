# wire_window_open_check の試験（unittest）。正常系（時間帯の中・外）、日をまたぐ時間帯、開始と終了が同じ時、範囲外の時刻（neo 側の ValueError）、必須キー欠落、型違い（bool・文字列・float）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_window_open_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["時間帯の中の時に True の result になることを確かめる","時間帯の外の時に False の result になることを確かめる","日をまたぐ時間帯で判定が正しいことを確かめる","開始と終了が同じ時に False になることを確かめる","時刻が範囲外の時に neo 側の ValueError になることを確かめる","必須キー（now_hour・start_hour・end_hour）が無い時に ValueError になることを確かめる","型が違う時（bool、文字列、float）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_window_open_check as wire


class TestWireWindowOpenCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 同日の時間帯の中（開始以上・終了未満）なら True を result に入れて返す
    def test_run_returns_true_inside_window(self):
        result = wire.run({"now_hour": 10, "start_hour": 9, "end_hour": 17})
        self.assertEqual(result, {"result": True})

    # 正常系: 同日の時間帯の外なら False を返す
    def test_run_returns_false_outside_window(self):
        result = wire.run({"now_hour": 20, "start_hour": 9, "end_hour": 17})
        self.assertEqual(result, {"result": False})

    # 境界: 開始時刻ちょうどは含まれ、終了時刻ちょうどは含まれない
    def test_run_boundaries_start_inclusive_end_exclusive(self):
        self.assertEqual(
            wire.run({"now_hour": 9, "start_hour": 9, "end_hour": 17}),
            {"result": True},
        )
        self.assertEqual(
            wire.run({"now_hour": 17, "start_hour": 9, "end_hour": 17}),
            {"result": False},
        )

    # 日をまたぐ時間帯（開始が終了より大きい）: 開始以上の時も、終了未満の時も True になる
    def test_run_midnight_crossing_window(self):
        self.assertEqual(
            wire.run({"now_hour": 23, "start_hour": 22, "end_hour": 6}),
            {"result": True},
        )
        self.assertEqual(
            wire.run({"now_hour": 3, "start_hour": 22, "end_hour": 6}),
            {"result": True},
        )
        self.assertEqual(
            wire.run({"now_hour": 12, "start_hour": 22, "end_hour": 6}),
            {"result": False},
        )

    # 境界: 開始と終了が同じ時は空の時間帯として False になる（neo 側の判定に従う）
    def test_run_same_start_and_end_is_false_for_any_hour(self):
        for now in (0, 12, 23):
            with self.subTest(now=now):
                result = wire.run({"now_hour": now, "start_hour": 5, "end_hour": 5})
                self.assertEqual(result, {"result": False})

    # 範囲外: 時刻が 0〜23 の外なら neo 側の ValueError がそのまま出る
    def test_run_out_of_range_hour_raises_value_error(self):
        bad_cases = (
            {"now_hour": 24, "start_hour": 9, "end_hour": 17},
            {"now_hour": 10, "start_hour": -1, "end_hour": 17},
            {"now_hour": 10, "start_hour": 9, "end_hour": 99},
        )
        for params in bad_cases:
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（now_hour・start_hour・end_hour）のどれかが無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        full = {"now_hour": 10, "start_hour": 9, "end_hour": 17}
        for key in full:
            with self.subTest(key=key):
                params = {k: v for k, v in full.items() if k != key}
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型が違う時（bool）は int の型違いとして ValueError にする
    def test_run_bool_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"now_hour": True, "start_hour": 9, "end_hour": 17})

    # 型が違う時（文字列・None）は ValueError にする
    def test_run_string_or_none_value_raises_value_error(self):
        for bad in ("10", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"now_hour": bad, "start_hour": 9, "end_hour": 17})

    # 型が違う時（float）は int の引数として ValueError にする（float は整数の代わりにしない）
    def test_run_float_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"now_hour": 10.0, "start_hour": 9, "end_hour": 17})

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
        with mock.patch.object(wire, "_TARGET", lambda now_hour, start_hour, end_hour: True):
            out = wire.run({"now_hour": 10, "start_hour": 9, "end_hour": 17})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"now_hour": 10, "start_hour": 9, "end_hour": 17}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_window_open_check_op")


if __name__ == "__main__":
    unittest.main()
