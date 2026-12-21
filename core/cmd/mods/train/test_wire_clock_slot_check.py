# wire_clock_slot_check の試験（unittest）。正常系・範囲外（0と上限、超過、負の値）、必須キー欠落、型違い（str・float・None・list・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_clock_slot_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正しい時と分が HH:MM の {\"result\": 値} になることを確かめる","0 と上限（23 時 59 分）が受け付けられることを確かめる","時や分が範囲外（24・60・負の値）の時に ValueError になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict の時はそのまま返り、dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_clock_slot_check as wire


class TestWireClockSlotCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 時と分が 2 桁の HH:MM になり、{"result": 値} に包まれる
    def test_run_returns_formatted_time(self):
        result = wire.run({"hour": 9, "minute": 5})
        self.assertEqual(result, {"result": "09:05"})

    # 正常系: 2 桁の時と分はそのまま HH:MM になる
    def test_run_formats_two_digit_values(self):
        result = wire.run({"hour": 13, "minute": 45})
        self.assertEqual(result, {"result": "13:45"})

    # 境界: 0 時 0 分は 00:00 になる
    def test_run_accepts_zero_values(self):
        result = wire.run({"hour": 0, "minute": 0})
        self.assertEqual(result, {"result": "00:00"})

    # 境界: 上限（23 時 59 分）は許容され 23:59 になる
    def test_run_accepts_upper_limits(self):
        result = wire.run({"hour": 23, "minute": 59})
        self.assertEqual(result, {"result": "23:59"})

    # 範囲外: 時が 24 の時は neo 側の ValueError がそのまま出る
    def test_run_hour_over_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"hour": 24, "minute": 0})

    # 範囲外: 分が 60 の時は neo 側の ValueError がそのまま出る
    def test_run_minute_over_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"hour": 0, "minute": 60})

    # 範囲外: 負の値は neo 側の ValueError がそのまま出る
    def test_run_negative_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"hour": -1, "minute": 0})
        with self.assertRaises(ValueError):
            wire.run({"hour": 0, "minute": -1})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（hour）が無い時は ValueError にする
    def test_run_missing_hour_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"minute": 5})

    # 必須キー（minute）が無い時は ValueError にする
    def test_run_missing_minute_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"hour": 9})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"h": 9, "minute": 5})

    # 型が違う時（int でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("9", 9.5, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"hour": bad, "minute": 5})
                with self.assertRaises(ValueError):
                    wire.run({"hour": 9, "minute": bad})

    # bool は int の部分型だが、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"hour": True, "minute": 5})
        with self.assertRaises(ValueError):
            wire.run({"hour": 9, "minute": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([9, 5])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda hour, minute: True):
            result = wire.run({"hour": 1, "minute": 2})
        self.assertEqual(result, {"result": True})

    # 戻り値が dict の時は包まず、そのまま返す（neo の戻り値を差し替えて確かめる）
    def test_run_returns_dict_result_as_is(self):
        with mock.patch.object(wire, "_TARGET", lambda hour, minute: {"ok": True}):
            result = wire.run({"hour": 1, "minute": 2})
        self.assertEqual(result, {"ok": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"hour": 9, "minute": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_clock_slot_check_op")


if __name__ == "__main__":
    unittest.main()
