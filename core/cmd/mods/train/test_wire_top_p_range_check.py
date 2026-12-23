# wire_top_p_range_check の試験（unittest）。正常系（範囲内・境界）、範囲外（0.0・1.5・NaN）、int の受け付け、bool・文字列・None の型違い、必須キー欠落、params の型違い（省略・list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_top_p_range_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True になることを確かめる","上限 1.0 は ok、下限 0.0 は範囲外になることを確かめる","範囲外の値で problems に「top_p の範囲外」が入ることを確かめる","int の値を float の引数として受け付けることを確かめる","bool・文字列・None を ValueError にすることを確かめる","必須キー（top_p）が無い時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_top_p_range_check as wire


class TestWireTopPRangeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内（0.9）なら ok が True で problems は空
    def test_run_ok_for_value_in_range(self):
        result = wire.run({"top_p": 0.9})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限 1.0 は範囲内として ok が True
    def test_run_ok_at_upper_bound(self):
        self.assertEqual(wire.run({"top_p": 1.0}), {"ok": True, "problems": []})

    # 境界: 下限 0.0 は範囲外（0.0 より大きい必要がある）として ok が False
    def test_run_not_ok_at_lower_bound(self):
        self.assertEqual(
            wire.run({"top_p": 0.0}),
            {"ok": False, "problems": ["top_p の範囲外"]},
        )

    # 範囲外: 1.0 を超える値は ok が False で problems に一件入る
    def test_run_not_ok_above_upper_bound(self):
        self.assertEqual(
            wire.run({"top_p": 1.5}),
            {"ok": False, "problems": ["top_p の範囲外"]},
        )

    # 範囲外: 負の値は ok が False
    def test_run_not_ok_for_negative_value(self):
        self.assertFalse(wire.run({"top_p": -0.1})["ok"])

    # 範囲外: NaN は比較が偽になるため範囲外として ok が False
    def test_run_not_ok_for_nan(self):
        self.assertEqual(
            wire.run({"top_p": math.nan}),
            {"ok": False, "problems": ["top_p の範囲外"]},
        )

    # 型: int の 1 は float の引数として受け付け、範囲内なら ok が True
    def test_run_accepts_int_for_float_slot(self):
        self.assertEqual(wire.run({"top_p": 1}), {"ok": True, "problems": []})

    # 型: bool の True は数値として扱わず ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"top_p": True})

    # 型: 文字列は ValueError にする
    def test_run_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"top_p": "0.5"})

    # 型: None は ValueError にする
    def test_run_none_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"top_p": None})

    # 必須キー（top_p）が無い時は ValueError にする
    def test_run_missing_top_p_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.5})

    # 省略: params を省略すると空の dict とみなされ、top_p が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0.5])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda top_p: True):
            out = wire.run({"top_p": 0.5})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"top_p": 1.5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_top_p_range_check_op")


if __name__ == "__main__":
    unittest.main()
