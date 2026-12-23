# wire_window_hour_check の試験（unittest）。正常系（窓の内・外・夜をまたぐ窓・終日）、範囲外（neo 側の ValueError）、必須キー欠落、型違い（bool・文字列・小数）、params の型違い、非 dict の結果の包み、params が変更されないこと、既知の余分なキーの無視、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_window_hour_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["窓の内の時に ok が True になることを確かめる","窓の外の時に ok が False と問題の一覧になることを確かめる","夜をまたぐ窓と終日の窓の判定を確かめる","範囲外の時刻は neo 側の ValueError になることを確かめる","必須キー（start・end・now）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・小数）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_window_hour_check as wire


class TestWireWindowHourCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 窓の内（9 以上 17 未満の 10 時）なら ok が True で問題は空
    def test_run_inside_window_is_ok(self):
        result = wire.run({"start": 9, "end": 17, "now": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 窓の外（9 から 17 の外の 20 時）なら ok が False で問題の説明を持つ
    def test_run_outside_window_lists_problem(self):
        result = wire.run({"start": 9, "end": 17, "now": 20})
        self.assertEqual(result, {"ok": False, "problems": ["学習の時間帯の外"]})

    # 境界: 窓の開始の時は含まれ、終了の時は含まれない
    def test_run_window_start_included_end_excluded(self):
        self.assertTrue(wire.run({"start": 9, "end": 17, "now": 9})["ok"])
        self.assertFalse(wire.run({"start": 9, "end": 17, "now": 17})["ok"])

    # 夜をまたぐ窓（22 から 6 まで）: 23 時と 3 時は窓の内、12 時は窓の外
    def test_run_overnight_window(self):
        self.assertTrue(wire.run({"start": 22, "end": 6, "now": 23})["ok"])
        self.assertTrue(wire.run({"start": 22, "end": 6, "now": 3})["ok"])
        self.assertFalse(wire.run({"start": 22, "end": 6, "now": 12})["ok"])

    # 境界: 開始と終了が同じ時は終日の窓とみなし、どの時刻も窓の内になる
    def test_run_same_start_end_is_all_day(self):
        for now in (0, 12, 23):
            with self.subTest(now=now):
                self.assertTrue(wire.run({"start": 5, "end": 5, "now": now})["ok"])

    # 範囲外: 時刻が 0〜23 の外なら neo 側の ValueError がそのまま出る
    def test_run_out_of_range_hour_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"start": 9, "end": 17, "now": 24})
        with self.assertRaises(ValueError):
            wire.run({"start": -1, "end": 17, "now": 10})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（start・end・now）のどれかが無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        for params in (
            {"end": 17, "now": 10},
            {"start": 9, "now": 10},
            {"start": 9, "end": 17},
        ):
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型が違う時（bool）は int の型違いとして ValueError にする
    def test_run_bool_hour_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"start": True, "end": 17, "now": 10})

    # 型が違う時（文字列・小数・None）は ValueError にする
    def test_run_non_int_hour_raises_value_error(self):
        for bad in ("10", 10.0, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"start": 9, "end": 17, "now": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([9, 17, 10])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda start, end, now: True):
            out = wire.run({"start": 9, "end": 17, "now": 10})
        self.assertEqual(out, {"result": True})

    # 余分なキーは読まれず、結果は必須キーだけで決まる
    def test_run_ignores_extra_keys(self):
        result = wire.run({"start": 9, "end": 17, "now": 10, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"start": 9, "end": 17, "now": 20}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_window_hour_check_op")


if __name__ == "__main__":
    unittest.main()
