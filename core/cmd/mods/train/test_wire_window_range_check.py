# wire_window_range_check の試験（unittest）。正常系（範囲内・日付またぎ）、範囲外・同時刻（problems に入る）、必須キー欠落、型違い（bool・float・文字列）、params の型違い（省略・None・list）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_window_range_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内で同時刻でない時に ok が True で problems が空になることを確かめる","開始が終了より大きい時に crosses_midnight が True になることを確かめる","範囲外の時域に problems が入り ok が False になることを確かめる","両方が範囲外の時に問題が二件になることを確かめる","開始と終了が同じ時に問題になることを確かめる","必須キー（start_hour・end_hour）が無い時に ValueError になることを確かめる","型が違う時（bool・float・文字列）に ValueError になることを確かめる","params が省略・None・list の時の挙動（空の dict とみなす・TypeError）を確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_window_range_check as wire


class TestWireWindowRangeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内で同時刻でない日中の時間帯は ok が True で problems が空になる
    def test_run_valid_daytime_window_is_ok(self):
        result = wire.run({"start_hour": 9, "end_hour": 17})
        self.assertEqual(result, {"ok": True, "problems": [], "crosses_midnight": False})

    # 正常系: 開始が終了より大きい時は日付をまたぐと判定される
    def test_run_crossing_midnight_is_flagged(self):
        result = wire.run({"start_hour": 22, "end_hour": 6})
        self.assertEqual(result, {"ok": True, "problems": [], "crosses_midnight": True})

    # 境界: 範囲の両端（0 と 23）は有効で、日付をまたぐ判定になる
    def test_run_boundary_hours_are_valid(self):
        result = wire.run({"start_hour": 23, "end_hour": 0})
        self.assertEqual(result, {"ok": True, "problems": [], "crosses_midnight": True})

    # 範囲外: 開始時刻が 24 なら問題が一件入り ok は False になる
    def test_run_start_out_of_range_lists_problem(self):
        result = wire.run({"start_hour": 24, "end_hour": 5})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("開始時刻", result["problems"][0])
        self.assertFalse(result["crosses_midnight"])

    # 範囲外: 終了時刻が負なら問題が一件入る
    def test_run_end_out_of_range_lists_problem(self):
        result = wire.run({"start_hour": 5, "end_hour": -1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("終了時刻", result["problems"][0])

    # 範囲外: 両方が範囲外なら問題が二件入り、日付またぎは判定しない
    def test_run_both_out_of_range_lists_two_problems(self):
        result = wire.run({"start_hour": 30, "end_hour": -5})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)
        self.assertFalse(result["crosses_midnight"])

    # 境界: 開始と終了が同じ時刻なら問題になり ok は False になる
    def test_run_same_hour_is_problem(self):
        result = wire.run({"start_hour": 10, "end_hour": 10})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("同じ", result["problems"][0])

    # 必須キー（start_hour）が無い時は ValueError にする
    def test_run_missing_start_hour_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"end_hour": 5})

    # 必須キー（end_hour）が無い時は ValueError にする
    def test_run_missing_end_hour_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"start_hour": 5})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（bool）は整数として通さず ValueError にする
    def test_run_bool_hour_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"start_hour": True, "end_hour": 5})
        with self.assertRaises(ValueError):
            wire.run({"start_hour": 5, "end_hour": False})

    # 型が違う時（float や文字列）は ValueError にする
    def test_run_non_int_hour_raises_value_error(self):
        for bad in (9.0, "9", None, [9]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"start_hour": bad, "end_hour": 17})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"start_hour": 9, "end_hour": 17}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda start_hour, end_hour: True):
            out = wire.run({"start_hour": 9, "end_hour": 17})
        self.assertEqual(out, {"result": True})

    # 余分なキーは無視され、必須キーだけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"start_hour": 9, "end_hour": 17, "extra": "x"})
        self.assertTrue(result["ok"])

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"start_hour": 30, "end_hour": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_window_range_check_op")


if __name__ == "__main__":
    unittest.main()
