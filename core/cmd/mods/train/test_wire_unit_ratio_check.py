# wire_unit_ratio_check の試験（unittest）。正常系（範囲内・境界・int の受け入れ）、範囲外（上限・下限・NaN・無限大）、必須キー欠落・省略、型違い（bool・文字列・None）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_unit_ratio_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True と問題なしになることを確かめる","境界値 0.0 と 1.0 が受け入れられることを確かめる","int の 1 が float の枠として受け入れられることを確かめる","範囲外（上限超え・下限未満）で問題が一件の ok False になることを確かめる","NaN と無限大が問題として返ることを確かめる","必須キー（ratio）が無い時と省略の時に ValueError になることを確かめる","bool・文字列・None の時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_unit_ratio_check as wire


class TestWireUnitRatioCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の割合は ok が True で problems が空の dict を返す
    def test_run_returns_ok_for_value_in_range(self):
        result = wire.run({"ratio": 0.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 0.0 と上限 1.0 はどちらも正常として扱う
    def test_run_accepts_both_bounds(self):
        for value in (0.0, 1.0):
            with self.subTest(value=value):
                self.assertEqual(wire.run({"ratio": value}), {"ok": True, "problems": []})

    # int の受け入れ: float の枠に int の 1 を渡しても正常に検査される
    def test_run_accepts_int_for_float_slot(self):
        self.assertEqual(wire.run({"ratio": 1}), {"ok": True, "problems": []})
        self.assertEqual(wire.run({"ratio": 0}), {"ok": True, "problems": []})

    # 範囲外（上限超え）: 問題が一件の ok False になる
    def test_run_reports_value_above_upper_bound(self):
        result = wire.run({"ratio": 1.5})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外（下限未満）: 問題が一件の ok False になる
    def test_run_reports_value_below_lower_bound(self):
        result = wire.run({"ratio": -0.1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 異常な数値: NaN と無限大は問題として返り、例外にはならない
    def test_run_reports_nan_and_infinity(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                result = wire.run({"ratio": value})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 必須キー（ratio）が無い時は ValueError にする
    def test_run_missing_ratio_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.5})

    # 省略: params を省略すると空の dict とみなされ、ratio が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型違い（bool）: True と False は数値として扱わず ValueError にする
    def test_run_rejects_bool(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"ratio": bad})

    # 型違い（文字列・None・リスト）: 数値でなければ ValueError にする
    def test_run_rejects_non_numeric_types(self):
        for bad in ("0.5", None, [0.5]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"ratio": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"ratio": 0.5}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda ratio: True):
            out = wire.run({"ratio": 0.5})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない（余分なキーを含めても元の dict は同じまま）
    def test_run_does_not_modify_params(self):
        params = {"ratio": 1.5, "extra": "x"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_unit_ratio_check_op")


if __name__ == "__main__":
    unittest.main()
