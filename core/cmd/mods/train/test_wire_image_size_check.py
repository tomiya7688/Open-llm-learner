# wire_image_size_check の試験（unittest）。正常系（範囲内・境界値）、範囲外（ok が False と problems）、text の形、必須キー欠落、型違い（float・str・None・bool）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_image_size_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["両方の辺が範囲内の時に ok が True と text「幅×高さ」になることを確かめる","範囲の下限と上限（1 と 8192）が通ることを確かめる","範囲外の辺が problems に入り ok が False と text 空文字になることを確かめる","両方の辺が範囲外の時に problems が二件になることを確かめる","必須キー（width・height）が無い時に ValueError になることを確かめる","型が違う時（float・str・None・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_image_size_check as wire


class TestWireImageSizeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 両方の辺が範囲内なら ok が True、problems は空、text は「幅×高さ」になる
    def test_run_returns_text_when_in_range(self):
        result = wire.run({"width": 1024, "height": 768})
        self.assertEqual(result, {"ok": True, "problems": [], "text": "1024×768"})

    # 境界: 下限の 1 と上限の 8192 はどちらも範囲内として通る
    def test_run_accepts_min_and_max_bounds(self):
        result = wire.run({"width": 1, "height": 8192})
        self.assertEqual(result, {"ok": True, "problems": [], "text": "1×8192"})

    # 範囲外: 幅が 0 なら problems に幅の一件が入り、ok は False、text は空文字になる
    def test_run_width_below_min_is_reported(self):
        result = wire.run({"width": 0, "height": 100})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["幅 は 1 以上 8192 以下にしてください"])
        self.assertEqual(result["text"], "")

    # 範囲外: 高さが 8193 なら problems に高さの一件が入る
    def test_run_height_above_max_is_reported(self):
        result = wire.run({"width": 100, "height": 8193})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["高さ は 1 以上 8192 以下にしてください"])
        self.assertEqual(result["text"], "")

    # 範囲外: 両方の辺が範囲外なら problems は幅と高さの二件になる（順序は幅、高さ）
    def test_run_reports_both_sides_when_both_out_of_range(self):
        result = wire.run({"width": -1, "height": 9000})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)
        self.assertTrue(result["problems"][0].startswith("幅"))
        self.assertTrue(result["problems"][1].startswith("高さ"))
        self.assertEqual(result["text"], "")

    # 必須キー（width）が無い時は ValueError にする
    def test_run_missing_width_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"height": 100})

    # 必須キー（height）が無い時は ValueError にする
    def test_run_missing_height_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"width": 100})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（float・str・None）は ValueError にする
    def test_run_non_int_values_raise_value_error(self):
        for bad in (1.5, "100", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"width": bad, "height": 100})
                with self.assertRaises(ValueError):
                    wire.run({"width": 100, "height": bad})

    # 型が違う時（bool）は int の型違いとして ValueError にする
    def test_run_bool_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"width": True, "height": 100})
        with self.assertRaises(ValueError):
            wire.run({"width": 100, "height": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([100, 100])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda width, height: True):
            out = wire.run({"width": 100, "height": 100})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"width": 0, "height": 9000}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_image_size_check_op")


if __name__ == "__main__":
    unittest.main()
