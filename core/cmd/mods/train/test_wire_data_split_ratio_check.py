# wire_data_split_ratio_check の試験（unittest）。正常系（範囲内の割合）、範囲外（0.0・1.0・超過・NaN）、境界（微小な正の値）、省略・必須キー欠落、型違い（int・bool・str・None）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_split_ratio_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の割合で ok が True と problems の空を返すことを確かめる","範囲外（0.0・1.0・超過・負・NaN）で ok が False と問題の一覧を返すことを確かめる","必須キー（ratio）が無い・params が省略された時に ValueError になることを確かめる","型が違う時（int・bool・str・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_split_ratio_check as wire


class TestWireDataSplitRatioCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の割合（0.8）なら ok が True で問題の一覧が空の dict を返す
    def test_run_returns_ok_for_valid_ratio(self):
        result = wire.run({"ratio": 0.8})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 0.0 より大きい微小な値は範囲内として ok が True になる
    def test_run_accepts_small_positive_ratio(self):
        result = wire.run({"ratio": 0.0001})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 1.0 より小さい最大近傍の値は範囲内として ok が True になる
    def test_run_accepts_ratio_just_below_one(self):
        result = wire.run({"ratio": 0.9999})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 0.0 は範囲外（0.0 より大きい必要がある）なので ok が False になり問題が一件ある
    def test_run_rejects_zero(self):
        result = wire.run({"ratio": 0.0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 1.0 は範囲外（1.0 未満である必要がある）なので ok が False になる
    def test_run_rejects_one(self):
        result = wire.run({"ratio": 1.0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 1.0 を超える値と負の値は ok が False になる
    def test_run_rejects_out_of_range_values(self):
        for bad in (1.5, -0.3):
            with self.subTest(bad=bad):
                result = wire.run({"ratio": bad})
                self.assertFalse(result["ok"])
                self.assertTrue(result["problems"])

    # 範囲外: NaN は比較で範囲内にならないため ok が False になる
    def test_run_rejects_nan(self):
        result = wire.run({"ratio": float("nan")})
        self.assertFalse(result["ok"])
        self.assertTrue(result["problems"])

    # 省略: params を省略すると空の dict とみなされ、ratio が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（ratio）が無い時は ValueError にする
    def test_run_missing_ratio_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.5})

    # 型が違う時（int）は float ではないので ValueError にする
    def test_run_int_ratio_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"ratio": 1})

    # 型が違う時（bool）は数値として扱わず ValueError にする
    def test_run_bool_ratio_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"ratio": bad})

    # 型が違う時（str・None）は ValueError にする
    def test_run_non_numeric_ratio_raises_value_error(self):
        for bad in ("0.5", None):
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
        with mock.patch.object(wire, "_TARGET", lambda ratio: 42):
            out = wire.run({"ratio": 0.5})
        self.assertEqual(out, {"result": 42})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"ratio": 0.7}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_split_ratio_check_op")


if __name__ == "__main__":
    unittest.main()
