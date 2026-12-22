# wire_font_scale_check の試験（unittest）。正常系（範囲内）、境界（0.8 と 2.0 は範囲内）、範囲外（下限・上限の外）、int の受け付け、省略、dict 以外の params、必須キー欠落、bool・文字列・None の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_font_scale_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の float が ok になることを確かめる","0.8 と 2.0 の両端が範囲内になることを確かめる","範囲外（下限未満・上限超え）が ok False と問題の一覧になることを確かめる","int が float の枠として受け付けられることを確かめる","params を省略すると scale が無いので ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","必須キー（scale）が無い時に ValueError になることを確かめる","bool・文字列・None の値が ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_font_scale_check as wire


class TestWireFontScaleCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内（1.0）の時は ok が True で problems が空になる
    def test_run_in_range_is_ok(self):
        result = wire.run({"scale": 1.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 0.8 は両端を含むので範囲内になる
    def test_run_lower_bound_is_ok(self):
        result = wire.run({"scale": 0.8})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限 2.0 は両端を含むので範囲内になる
    def test_run_upper_bound_is_ok(self):
        result = wire.run({"scale": 2.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 下限 0.8 より小さい（0.79）は ok が False で問題が一件になる
    def test_run_below_lower_bound_reports_problem(self):
        result = wire.run({"scale": 0.79})
        self.assertEqual(result, {"ok": False, "problems": ["文字の大きさが範囲外"]})

    # 範囲外: 上限 2.0 より大きい（2.01）は ok が False で問題が一件になる
    def test_run_above_upper_bound_reports_problem(self):
        result = wire.run({"scale": 2.01})
        self.assertEqual(result, {"ok": False, "problems": ["文字の大きさが範囲外"]})

    # 範囲外: 0 や負の数も範囲外として ok が False になる
    def test_run_zero_and_negative_are_out_of_range(self):
        for bad in (0.0, -1.5):
            with self.subTest(bad=bad):
                result = wire.run({"scale": bad})
                self.assertFalse(result["ok"])

    # int の受け付け: 1 は float の枠として受け付けられ、範囲内なら ok になる
    def test_run_accepts_int_for_float_slot(self):
        result = wire.run({"scale": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると scale が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 必須キー（scale）が無い時は ValueError にする
    def test_run_missing_scale_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1.0})

    # 型違い: bool は数として拒否し ValueError にする（True は 1 とみなさない）
    def test_run_bool_scale_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"scale": bad})

    # 型違い: 文字列や None は ValueError にする
    def test_run_non_number_scale_raises_value_error(self):
        for bad in ("1.0", None, [1.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"scale": bad})

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda scale: True):
            out = wire.run({"scale": 1.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"scale": 0.5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_font_scale_check_op")


if __name__ == "__main__":
    unittest.main()
