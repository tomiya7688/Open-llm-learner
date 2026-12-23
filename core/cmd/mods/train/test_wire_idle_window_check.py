# wire_idle_window_check の試験（unittest）。正常系（時間帯が有効・空）、境界（0 と 23）、範囲外（負・24 以上）、必須キー欠落、型違い（bool・小数・文字列）、params の型違い（省略・list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_idle_window_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["有効な時間帯で ok が True と空の problems になることを確かめる","開始と終了が同じ時に「時間帯が空」の problems になることを確かめる","時刻の境界 0 と 23 が通ることを確かめる","時刻が範囲外の時に neo 側の ValueError になることを確かめる","必須キー（start_hour・end_hour）が無い時に ValueError になることを確かめる","型が違う時（bool・小数・文字列）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_idle_window_check as wire


class TestWireIdleWindowCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 開始と終了が異なれば ok が True で problems は空になる
    def test_run_valid_window_is_ok(self):
        result = wire.run({"start_hour": 9, "end_hour": 17})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 日をまたぐ時間帯（開始が終了より大きい）も有効として扱う
    def test_run_overnight_window_is_ok(self):
        result = wire.run({"start_hour": 22, "end_hour": 6})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外（空の時間帯）: 開始と終了が同じ時は「時間帯が空」の問題を一件返す
    def test_run_same_hours_reports_empty_window(self):
        result = wire.run({"start_hour": 5, "end_hour": 5})
        self.assertEqual(result, {"ok": False, "problems": ["時間帯が空"]})

    # 境界: 0 と 23 は有効な時刻として通る
    def test_run_accepts_boundary_hours(self):
        result = wire.run({"start_hour": 0, "end_hour": 23})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 範囲外の 24 は neo 側の ValueError になる
    def test_run_hour_24_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"start_hour": 24, "end_hour": 1})

    # 境界: 範囲外の -1 は neo 側の ValueError になる
    def test_run_negative_hour_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"start_hour": 1, "end_hour": -1})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（start_hour）が無い時は ValueError にする
    def test_run_missing_start_hour_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"end_hour": 17})

    # 必須キー（end_hour）が無い時は ValueError にする
    def test_run_missing_end_hour_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"start_hour": 9})

    # 型違い: bool は int として扱わず、start_hour と end_hour の両方で ValueError にする
    def test_run_bool_hours_raise_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"start_hour": True, "end_hour": 17})
        with self.assertRaises(ValueError):
            wire.run({"start_hour": 9, "end_hour": False})

    # 型違い: 小数や文字列は int ではないので ValueError にする
    def test_run_non_int_hours_raise_value_error(self):
        for bad in (9.0, "9", None, [9]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"start_hour": bad, "end_hour": 17})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([9, 17])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda start_hour, end_hour: True):
            out = wire.run({"start_hour": 9, "end_hour": 17})
        self.assertEqual(out, {"result": True})

    # 余分なキーは無視され、必要な二つの引数だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"start_hour": 9, "end_hour": 17, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"start_hour": 5, "end_hour": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_idle_window_check_op")


if __name__ == "__main__":
    unittest.main()
