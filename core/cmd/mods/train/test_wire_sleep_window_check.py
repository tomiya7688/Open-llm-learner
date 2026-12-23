# wire_sleep_window_check の試験（unittest）。正常系（停止時間帯の外・中）、境界（終了時刻は含まない・開始時刻は含む）、日をまたぐ時間帯、範囲外・同時刻の矛盾、必須キー欠落、型違い（bool・小数）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_sleep_window_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["停止時間帯の外では ok が True で problems が空になることを確かめる","停止時間帯の中では ok が False で「停止時間帯」の一件になることを確かめる","開始時刻は含み、終了時刻は含まないことを確かめる","日をまたぐ時間帯（開始が終了より大きい）の判定を確かめる","開始と終了が同じ時刻の時に neo 側の ValueError になることを確かめる","範囲外（0〜23 の外）の時に neo 側の ValueError になることを確かめる","必須キー（start・end・now）が無い時に ValueError になることを確かめる","型が違う時（bool、小数、文字列）に ValueError になることを確かめる","params が list・None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_sleep_window_check as wire


class TestWireSleepWindowCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・日またぎ・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 停止時間帯の外なら ok が True で problems が空になる
    def test_run_outside_window_is_ok(self):
        result = wire.run({"start": 9, "end": 17, "now": 20})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲内: 停止時間帯の中なら ok が False で「停止時間帯」の一件になる
    def test_run_inside_window_reports_problem(self):
        result = wire.run({"start": 9, "end": 17, "now": 12})
        self.assertEqual(result, {"ok": False, "problems": ["停止時間帯"]})

    # 境界: 開始時刻ちょうどは停止時間帯に含まれる
    def test_start_is_included(self):
        result = wire.run({"start": 9, "end": 17, "now": 9})
        self.assertFalse(result["ok"])

    # 境界: 終了時刻ちょうどは停止時間帯に含まれない
    def test_end_is_excluded(self):
        result = wire.run({"start": 9, "end": 17, "now": 17})
        self.assertTrue(result["ok"])

    # 日またぎ: 開始が終了より大きい時、深夜側（23 時）は停止時間帯に入る
    def test_wrap_midnight_late_hour_is_inside(self):
        result = wire.run({"start": 22, "end": 6, "now": 23})
        self.assertFalse(result["ok"])

    # 日またぎ: 深夜 0 時は停止時間帯に入る
    def test_wrap_midnight_zero_hour_is_inside(self):
        result = wire.run({"start": 22, "end": 6, "now": 0})
        self.assertFalse(result["ok"])

    # 日またぎ: 日中の時刻は停止時間帯の外になる
    def test_wrap_midnight_daytime_is_outside(self):
        result = wire.run({"start": 22, "end": 6, "now": 12})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 開始と終了が同じ時刻なら neo 側の ValueError になる
    def test_equal_start_end_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"start": 5, "end": 5, "now": 5})

    # 範囲外: 0〜23 の外の時刻は neo 側の ValueError になる
    def test_out_of_range_raises_value_error(self):
        for bad in ({"start": -1, "end": 6, "now": 3}, {"start": 1, "end": 24, "now": 3}, {"start": 1, "end": 6, "now": 24}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run(bad)

    # 必須キー（start・end・now）が無い時は ValueError にする
    def test_missing_key_raises_value_error(self):
        for missing in ("start", "end", "now"):
            params = {"start": 9, "end": 17, "now": 12}
            del params[missing]
            with self.subTest(missing=missing):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（bool）は整数の引数として ValueError にする
    def test_bool_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"start": True, "end": 17, "now": 12})

    # 型が違う時（小数・文字列）は ValueError にする
    def test_non_int_value_raises_value_error(self):
        for bad in (1.0, "9", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"start": 9, "end": 17, "now": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([9, 17, 12])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda start, end, now: True):
            out = wire.run({"start": 9, "end": 17, "now": 12})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"start": 22, "end": 6, "now": 23}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_sleep_window_check_op")


if __name__ == "__main__":
    unittest.main()
