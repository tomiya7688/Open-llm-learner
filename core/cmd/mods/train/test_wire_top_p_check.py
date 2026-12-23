# wire_top_p_check の試験（unittest）。正常系（上限・境界値）、範囲外（0.0・1.0 超え・NaN・無限大）、int の受け付けと変換、bool と文字列の型違い、必須キー欠落、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_top_p_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["有効な top-p（0.5・1.0）で ok が True になることを確かめる","0.0 と 1.0 超えと NaN と無限大で ok が False になることを確かめる","int の 1 を float に変換して受け付けることを確かめる","bool と文字列の型違いが ValueError になることを確かめる","必須キーが無い時と省略された時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_top_p_check as wire


class TestWireTopPCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 0.5 は有効範囲内なので ok が True で problems が空になる
    def test_run_accepts_mid_value(self):
        result = wire.run({"top_p": 0.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 1.0 は上限を含むので ok が True になる
    def test_run_accepts_upper_bound(self):
        result = wire.run({"top_p": 1.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 0.0 は下限を含まないので ok が False になり、「0.0 より大きい」の問題が一件入る
    def test_run_rejects_lower_bound_zero(self):
        result = wire.run({"top_p": 0.0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("0.0 より大きい", result["problems"][0])

    # 範囲外: 1.0 を超える値は ok が False になり、「1.0 以下」の問題が入る
    def test_run_rejects_above_upper_bound(self):
        result = wire.run({"top_p": 1.5})
        self.assertFalse(result["ok"])
        self.assertIn("1.0 以下", result["problems"][0])

    # 範囲外: 負の値は ok が False になる
    def test_run_rejects_negative(self):
        result = wire.run({"top_p": -0.1})
        self.assertFalse(result["ok"])

    # 範囲外: NaN は有限でないので ok が False になる
    def test_run_rejects_nan(self):
        result = wire.run({"top_p": math.nan})
        self.assertFalse(result["ok"])
        self.assertIn("有限", result["problems"][0])

    # 範囲外: 無限大は有限でないので ok が False になる
    def test_run_rejects_infinity(self):
        result = wire.run({"top_p": math.inf})
        self.assertFalse(result["ok"])

    # 型変換: int の 1 は float の 1.0 に変換されて受け付けられ、ok が True になる（neo 側は int を TypeError にするため、ok が True なら変換済み）
    def test_run_accepts_int_by_converting_to_float(self):
        result = wire.run({"top_p": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 型違い: int の 0 は変換後も範囲外なので ok が False になる
    def test_run_int_zero_is_out_of_range(self):
        result = wire.run({"top_p": 0})
        self.assertFalse(result["ok"])

    # 型違い: bool の True は数値の型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"top_p": bad})

    # 型違い: 文字列は ValueError にする
    def test_run_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"top_p": "0.5"})

    # 型違い: None は ValueError にする（float ではない値）
    def test_run_none_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"top_p": None})

    # 必須キー（top_p）が無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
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

    # run は params を変更しない（int の値も変換せず、元の dict の中身を保つ）
    def test_run_does_not_modify_params(self):
        params = {"top_p": 1}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_top_p_check_op")


if __name__ == "__main__":
    unittest.main()
