# wire_warmup_ratio_check の試験（unittest）。正常系（範囲内の値）、境界（0.0・0.3・int の受理）、範囲外（負数・0.3 超え・NaN・無限大）、必須キー欠落、型違い（文字列・None・bool）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_warmup_ratio_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True になることを確かめる","0.0 と 0.3 の境界、int の 0 を有効として確かめる","範囲外（負数・0.3 超え・NaN・無限大）で問題が一件になることを確かめる","必須キー（ratio）が無い時に ValueError になることを確かめる","型が違う時（文字列・None・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_warmup_ratio_check as wire


class TestWireWarmupRatioCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内（0.1）の値は ok が True で problems が空になる
    def test_run_returns_ok_for_in_range_ratio(self):
        result = wire.run({"ratio": 0.1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 0.0 はウォームアップなしを表す有効な値
    def test_run_accepts_zero_float(self):
        result = wire.run({"ratio": 0.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限 0.3 は有効な値
    def test_run_accepts_upper_bound(self):
        result = wire.run({"ratio": 0.3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: float の引数には int（0）も受け付ける
    def test_run_accepts_int_for_float_slot(self):
        result = wire.run({"ratio": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 負の値は問題が一件になる
    def test_run_negative_ratio_reports_one_problem(self):
        result = wire.run({"ratio": -0.1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 0.3 を超える値は問題が一件になる
    def test_run_above_upper_bound_reports_one_problem(self):
        result = wire.run({"ratio": 0.31})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: NaN と無限大は有限な数ではないので問題になる
    def test_run_non_finite_ratio_reports_problem(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad=bad):
                result = wire.run({"ratio": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 必須キー（ratio）が無い時は ValueError にする
    def test_run_missing_ratio_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.1})

    # 省略: params を省略すると空の dict とみなされ、ratio が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（文字列・None）は ValueError にする
    def test_run_non_numeric_ratio_raises_value_error(self):
        for bad in ("0.1", None, ["0.1"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"ratio": bad})

    # 型が違う時（bool）は数値として扱わず ValueError にする
    def test_run_bool_ratio_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"ratio": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"ratio": 0.1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda ratio: True):
            out = wire.run({"ratio": 0.1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"ratio": 0.5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_warmup_ratio_check_op")


if __name__ == "__main__":
    unittest.main()
