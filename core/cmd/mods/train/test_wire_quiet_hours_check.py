# wire_quiet_hours_check の試験（unittest）。正常系（時間帯内・外）、日をまたぐ時間帯、開始と終了が同じ時、範囲外、必須キー欠落、型違い（bool・文字列）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_quiet_hours_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["時間帯の内側の時刻で True になることを確かめる","時間帯の外側の時刻で False になることを確かめる","日をまたぐ時間帯で夜と朝が True、昼が False になることを確かめる","開始と終了が同じ時に False になることを確かめる","範囲外の値（0〜23 の外）で neo 側の ValueError になることを確かめる","必須キー（hour・start・end）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_quiet_hours_check as wire


class TestWireQuietHoursCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 日をまたがない時間帯の内側（開始以上・終了未満）なら True を result に包んで返す
    def test_run_inside_window_returns_true(self):
        result = wire.run({"hour": 10, "start": 9, "end": 17})
        self.assertEqual(result, {"result": True})

    # 正常系: 日をまたがない時間帯の外側なら False を返す
    def test_run_outside_window_returns_false(self):
        result = wire.run({"hour": 20, "start": 9, "end": 17})
        self.assertEqual(result, {"result": False})

    # 境界: 開始の時刻は含まれ、終了の時刻は含まれない
    def test_run_start_included_end_excluded(self):
        self.assertEqual(wire.run({"hour": 9, "start": 9, "end": 17}), {"result": True})
        self.assertEqual(wire.run({"hour": 17, "start": 9, "end": 17}), {"result": False})

    # 境界: 日をまたぐ時間帯（開始 > 終了）では、夜の時刻と朝の時刻が True、昼の時刻が False になる
    def test_run_overnight_window(self):
        self.assertEqual(wire.run({"hour": 23, "start": 22, "end": 6}), {"result": True})
        self.assertEqual(wire.run({"hour": 3, "start": 22, "end": 6}), {"result": True})
        self.assertEqual(wire.run({"hour": 12, "start": 22, "end": 6}), {"result": False})

    # 境界: 開始と終了が同じ時は時間帯が無いとみなして False にする
    def test_run_same_start_and_end_returns_false(self):
        self.assertEqual(wire.run({"hour": 5, "start": 5, "end": 5}), {"result": False})

    # 範囲外: 0〜23 の外の値は neo 側の ValueError がそのまま出る
    def test_run_out_of_range_raises_value_error(self):
        for bad in (
            {"hour": 24, "start": 1, "end": 2},
            {"hour": 1, "start": -1, "end": 2},
            {"hour": 1, "start": 1, "end": 24},
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run(bad)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（hour・start・end）のどれかが無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        for bad in (
            {"start": 1, "end": 2},
            {"hour": 1, "end": 2},
            {"hour": 1, "start": 2},
        ):
            with self.subTest(bad=sorted(bad)):
                with self.assertRaises(ValueError):
                    wire.run(bad)

    # 型が違う時（bool・文字列・None）は ValueError にする（bool は int として扱わない）
    def test_run_wrong_type_raises_value_error(self):
        for bad in (
            {"hour": True, "start": 1, "end": 2},
            {"hour": 1, "start": False, "end": 2},
            {"hour": "10", "start": 1, "end": 2},
            {"hour": 1, "start": 1, "end": None},
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run(bad)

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
        with mock.patch.object(wire, "_TARGET", lambda hour, start, end: True):
            out = wire.run({"hour": 1, "start": 1, "end": 2})
        self.assertEqual(out, {"result": True})

    # 戻り値が dict の時は包まずにそのまま返す
    def test_run_passes_dict_result_through(self):
        with mock.patch.object(wire, "_TARGET", lambda hour, start, end: {"ok": 1}):
            out = wire.run({"hour": 1, "start": 1, "end": 2})
        self.assertEqual(out, {"ok": 1})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"hour": 23, "start": 22, "end": 6}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_quiet_hours_check_op")


if __name__ == "__main__":
    unittest.main()
