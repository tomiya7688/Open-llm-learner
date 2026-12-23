# wire_schedule_slot_check の試験（unittest）。正常系（異なる時刻）、境界（0 と 23）、範囲外、同時刻、必須キー欠落、型違い（bool・文字列・None）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_schedule_slot_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["開始と終了が異なる時に ok が True になることを確かめる","開始と終了が同じ時に ok が False と問題の説明になることを確かめる","0 と 23 の境界を確かめる","範囲外（-1・24）の時に neo 側の ValueError になることを確かめる","必須キー（start・end）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_schedule_slot_check as wire


class TestWireScheduleSlotCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 開始と終了が異なれば ok が True で問題の一覧は空になる
    def test_run_ok_when_start_and_end_differ(self):
        result = wire.run({"start": 9, "end": 17})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 同じ時刻なら ok が False になり、理由が problems に入る
    def test_run_same_hour_is_not_ok(self):
        result = wire.run({"start": 10, "end": 10})
        self.assertEqual(result, {"ok": False, "problems": ["開始と終了が同じ"]})

    # 境界: 0 と 23 は有効な時刻として受け付ける
    def test_run_accepts_boundary_hours(self):
        self.assertEqual(wire.run({"start": 0, "end": 23}), {"ok": True, "problems": []})
        self.assertEqual(wire.run({"start": 23, "end": 0}), {"ok": True, "problems": []})

    # 範囲外: -1 や 24 は neo 側の ValueError がそのまま出る
    def test_run_out_of_range_raises_value_error(self):
        for start, end in ((-1, 5), (5, 24), (24, 5), (0, -1)):
            with self.subTest(start=start, end=end):
                with self.assertRaises(ValueError):
                    wire.run({"start": start, "end": end})

    # 省略: params を省略すると空の dict とみなされ、start が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（start）が無い時は ValueError にする
    def test_run_missing_start_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"end": 5})

    # 必須キー（end）が無い時は ValueError にする
    def test_run_missing_end_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"start": 5})

    # 型が違う時（bool・文字列・None）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (True, "9", None, 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"start": bad, "end": 5})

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
        with mock.patch.object(wire, "_TARGET", lambda start, end: True):
            out = wire.run({"start": 9, "end": 17})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"start": 9, "end": 9}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 関数の引数に無い余分なキーは無視され、結果は変わらない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"start": 1, "end": 2, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_schedule_slot_check_op")


if __name__ == "__main__":
    unittest.main()
