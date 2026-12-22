# wire_font_size_check の試験（unittest）。正常系（範囲内・境界）、範囲外（問題の返却）、必須キー欠落、型違い（str・float・bool・None）、params の型違い（省略・list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_font_size_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内（10 と 32 を含む）の値で ok が True になることを確かめる","範囲外（9 と 33）の値で ok が False と問題の一覧になることを確かめる","必須キー（size）が無い時に ValueError になることを確かめる","型が違う時（str・float・None・bool）に ValueError になることを確かめる","params が省略された時に ValueError になることを確かめる（size が無いため）","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_font_size_check as wire


class TestWireFontSizeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内（12）なら ok が True で problems は空になる
    def test_run_ok_for_size_in_range(self):
        result = wire.run({"size": 12})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 10 と上限 32 は範囲内として ok が True になる
    def test_run_accepts_both_boundaries(self):
        for size in (10, 32):
            with self.subTest(size=size):
                self.assertEqual(wire.run({"size": size}), {"ok": True, "problems": []})

    # 範囲外: 下限より小さい 9 は ok が False で問題が一件入る
    def test_run_below_lower_bound_reports_problem(self):
        result = wire.run({"size": 9})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["文字サイズは 10 以上 32 以下にしてください"])

    # 範囲外: 上限より大きい 33 は ok が False で問題が一件入る
    def test_run_above_upper_bound_reports_problem(self):
        result = wire.run({"size": 33})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["文字サイズは 10 以上 32 以下にしてください"])

    # 範囲外: 負の値や 0 も範囲外として問題が入る
    def test_run_zero_and_negative_are_out_of_range(self):
        for size in (0, -5):
            with self.subTest(size=size):
                result = wire.run({"size": size})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 省略: params を省略すると空の dict とみなされ、size が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（size）が無い時は ValueError にする
    def test_run_missing_size_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 12})

    # 型が違う時（str・float・None）は ValueError にする
    def test_run_non_int_size_raises_value_error(self):
        for bad in ("12", 12.0, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"size": bad})

    # 型が違う時（bool）は整数として扱わず ValueError にする
    def test_run_bool_size_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"size": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"size": 12}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda size: True):
            out = wire.run({"size": 12})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない（範囲外の入力でも変更されないことを確かめる）
    def test_run_does_not_modify_params(self):
        params = {"size": 9}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_font_size_check_op")


if __name__ == "__main__":
    unittest.main()
