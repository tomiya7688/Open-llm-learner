# wire_contrast_ratio_check の試験（unittest）。正常系（白黒・同値・順序入れ替え）、範囲外（0〜1 の外、非有限）、4.5 の前後、必須キー欠落、型違い（str・None・list・bool）、整数の許容、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_contrast_ratio_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["白黒のコントラスト比が 21 付近で ok になることを確かめる","同じ輝度の時に比が 1 で ok が False になり problems に一件入ることを確かめる","前景と背景を入れ替えても比が同じになることを確かめる","4.5 の前後の値で ok が切り替わることを確かめる","0 未満・1 超・非有限の値は neo 側の ValueError になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（str・None・list・bool）に ValueError になることを確かめる","整数の値は float の引数として受け付けることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_contrast_ratio_check as wire


class TestWireContrastRatioCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 白（1）と黒（0）の比は 21 で、ok は True、problems は空になる
    def test_run_black_on_white_is_ok(self):
        result = wire.run({"fg": 0, "bg": 1})
        self.assertTrue(result["ok"])
        self.assertAlmostEqual(result["ratio"], 21.0)
        self.assertEqual(result["problems"], [])

    # 正常系: 前景と背景を入れ替えても比は同じで、ok になる
    def test_run_swapped_order_gives_same_ratio(self):
        a = wire.run({"fg": 0.5, "bg": 0})
        b = wire.run({"fg": 0, "bg": 0.5})
        self.assertEqual(a, b)
        self.assertTrue(a["ok"])

    # 範囲外（比が 4.5 未満）: ok が False になり、「コントラスト比が 4.5 未満です」が一件入る
    def test_run_reports_problem_when_ratio_too_low(self):
        result = wire.run({"fg": 0.3, "bg": 0.2})
        self.assertFalse(result["ok"])
        self.assertAlmostEqual(result["ratio"], 1.4)
        self.assertEqual(result["problems"], ["コントラスト比が 4.5 未満です"])

    # 境界: 同じ輝度（比 1）は ok が False になる
    def test_run_same_luminance_is_not_ok(self):
        result = wire.run({"fg": 0.5, "bg": 0.5})
        self.assertFalse(result["ok"])
        self.assertAlmostEqual(result["ratio"], 1.0)

    # 境界: 4.5 を少し上回る組は ok、少し下回る組は ok が False になる
    def test_run_boundary_around_4_5(self):
        above = wire.run({"fg": 0.18, "bg": 0})
        below = wire.run({"fg": 0.17, "bg": 0})
        self.assertTrue(above["ok"])
        self.assertFalse(below["ok"])

    # 整数の値（0 や 1）は float の引数として受け付ける
    def test_run_accepts_int_values(self):
        result = wire.run({"fg": 1, "bg": 0})
        self.assertTrue(result["ok"])
        self.assertAlmostEqual(result["ratio"], 21.0)

    # 範囲外: 0 未満・1 超の値は neo 側の ValueError がそのまま出る
    def test_run_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"fg": 1.5, "bg": 0})
        with self.assertRaises(ValueError):
            wire.run({"fg": 0.5, "bg": -0.1})

    # 範囲外: 非有限（NaN・無限大）は neo 側の ValueError がそのまま出る
    def test_run_non_finite_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"fg": math.nan, "bg": 0.5})
        with self.assertRaises(ValueError):
            wire.run({"fg": 0.5, "bg": math.inf})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（fg）が無い時は ValueError にする
    def test_run_missing_fg_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"bg": 0.5})

    # 必須キー（bg）が無い時は ValueError にする
    def test_run_missing_bg_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"fg": 0.5})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"foreground": 0.5, "bg": 0.5})

    # 型が違う時（数値でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("0.5", None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"fg": bad, "bg": 0.5})
                with self.assertRaises(ValueError):
                    wire.run({"fg": 0.5, "bg": bad})

    # bool は int の部分型だが、数値の型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"fg": True, "bg": 0.5})
        with self.assertRaises(ValueError):
            wire.run({"fg": 0.5, "bg": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0, 1])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda fg, bg: True):
            result = wire.run({"fg": 0.5, "bg": 0.5})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"fg": 0.3, "bg": 0.2}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_contrast_ratio_check_op")


if __name__ == "__main__":
    unittest.main()
