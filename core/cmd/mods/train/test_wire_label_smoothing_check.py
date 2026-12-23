# wire_label_smoothing_check の試験（unittest）。正常系（範囲内）、境界（0 と 0.3 ちょうど、int の受け付け）、範囲外（負・0.3 超え・NaN）、必須キー欠落、型違い（文字列・None・bool）、params の型違いと省略、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_label_smoothing_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True になることを確かめる","0 と 0.3 ちょうどが境界として許されることを確かめる","int の 0 が float の引数として受け付けられることを確かめる","負・0.3 を超える値・NaN で ok が False と problems の付与になることを確かめる","value が無い時に ValueError になることを確かめる","型が違う時（文字列・None・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_label_smoothing_check as wire


class TestWireLabelSmoothingCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 0.1 は範囲内なので ok が True で problems は空になる
    def test_run_ok_for_value_in_range(self):
        result = wire.run({"value": 0.1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 0 ちょうどは許される
    def test_run_accepts_zero_boundary(self):
        result = wire.run({"value": 0.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 0.3 ちょうどは許される
    def test_run_accepts_upper_boundary(self):
        result = wire.run({"value": 0.3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: int の 0 は float の引数として受け付けられる
    def test_run_accepts_int_for_float_slot(self):
        result = wire.run({"value": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 0.5 は 0.3 を超えるので ok が False になり、問題が一件付く
    def test_run_reports_value_above_upper_bound(self):
        result = wire.run({"value": 0.5})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 負の値は ok が False になり、問題が一件付く
    def test_run_reports_negative_value(self):
        result = wire.run({"value": -0.1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: NaN は有限でないので ok が False になる（例外にはしない）
    def test_run_reports_nan_without_raising(self):
        result = wire.run({"value": float("nan")})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 必須キー（value）が無い時は ValueError にする
    def test_run_missing_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.1})

    # 省略: params を省略すると空の dict とみなされ、value が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（文字列・None・bool）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("0.1", None, True, False, [0.1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"value": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"value": 0.1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda value: True):
            out = wire.run({"value": 0.1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"value": 0.5, "extra": "keep"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 結果は neo 側の label_smoothing_check と同じである（包み直しをしないことを確かめる）
    def test_run_matches_neo_result(self):
        from neo_label_smoothing_check import label_smoothing_check

        for value in (0.0, 0.2, 0.3, 0.31, -0.01):
            with self.subTest(value=value):
                self.assertEqual(wire.run({"value": value}), label_smoothing_check(value))

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_label_smoothing_check_op")


if __name__ == "__main__":
    unittest.main()
