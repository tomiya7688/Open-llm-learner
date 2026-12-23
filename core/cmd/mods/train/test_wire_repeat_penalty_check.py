# wire_repeat_penalty_check の試験（unittest）。正常系（範囲内の float と int、境界値）、範囲外（問題の報告）、bool・文字列・None の型違い、NaN と無限大、必須キー欠落、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_repeat_penalty_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True になることを確かめる","境界値 1.0 と 2.0 が範囲内として扱われることを確かめる","範囲外の値で problems に問題が入ることを確かめる","int を float の引数として受け入れることを確かめる","bool・文字列・None の型違いが ValueError になることを確かめる","NaN と無限大が ValueError になることを確かめる","必須キー（value）が無い時と params の省略時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_repeat_penalty_check as wire


class TestWireRepeatPenaltyCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の float（1.5）は問題が無く ok が True になる
    def test_run_returns_ok_for_value_in_range(self):
        result = wire.run({"value": 1.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 1.0 は範囲内として ok になる
    def test_run_accepts_lower_bound(self):
        result = wire.run({"value": 1.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限 2.0 は範囲内として ok になる
    def test_run_accepts_upper_bound(self):
        result = wire.run({"value": 2.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 型: int（1）は float の引数として受け入れられ、範囲内なら ok になる
    def test_run_accepts_int_for_float_slot(self):
        result = wire.run({"value": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 下限より小さい値（0.5）は ok が False で問題が一件入る
    def test_run_reports_value_below_range(self):
        result = wire.run({"value": 0.5})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 上限より大きい値（3）は ok が False で問題が一件入る
    def test_run_reports_value_above_range(self):
        result = wire.run({"value": 3})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 型違い: bool（True と False）は数値として扱わず ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"value": bad})

    # 型違い: 文字列と None は ValueError にする
    def test_run_non_numeric_raises_value_error(self):
        for bad in ("1.5", None, [1.5]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"value": bad})

    # 値の異常: NaN と無限大は neo 側の ValueError がそのまま出る
    def test_run_non_finite_raises_value_error(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"value": bad})

    # 必須キー（value）が無い時は ValueError にする
    def test_run_missing_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1.5})

    # 省略: params を省略すると空の dict とみなされ、value が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1.5])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda value: True):
            out = wire.run({"value": 1.5})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"value": 1}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_repeat_penalty_check_op")


if __name__ == "__main__":
    unittest.main()
