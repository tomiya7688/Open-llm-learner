# wire_vocab_check の試験（unittest）。正常系（範囲内）、境界（1 と 200000）、範囲外（0 と 200001）、必須キー欠落、型違い（bool・str・float）、params の型違い（list・None）、省略、非 dict の結果の包み、params が変更されないこと、余分なキーの無視、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_vocab_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True になることを確かめる","下限 1 と上限 200000 の両端が範囲内になることを確かめる","範囲外（0・200001）で ok が False になり問題が一件入ることを確かめる","必須キー（vocab）が無い時に ValueError になることを確かめる","型が違う時（bool・str・float）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると空の dict とみなされ、vocab が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","余分なキーは無視されることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_vocab_check as wire


class TestWireVocabCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の値（1000）なら ok が True で problems は空になる
    def test_run_in_range_is_ok(self):
        result = wire.run({"vocab": 1000})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 1 は範囲内として ok が True になる
    def test_run_lower_bound_is_ok(self):
        result = wire.run({"vocab": 1})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 境界: 上限 200000 は範囲内として ok が True になる
    def test_run_upper_bound_is_ok(self):
        result = wire.run({"vocab": 200000})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 範囲外: 下限より小さい 0 は ok が False になり、問題が一件入る
    def test_run_below_lower_bound_reports_problem(self):
        result = wire.run({"vocab": 0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 上限より大きい 200001 は ok が False になり、問題が一件入る
    def test_run_above_upper_bound_reports_problem(self):
        result = wire.run({"vocab": 200001})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 負の値も範囲外として ok が False になる
    def test_run_negative_value_reports_problem(self):
        result = wire.run({"vocab": -5})
        self.assertFalse(result["ok"])

    # 必須キー（vocab）が無い時は ValueError にする
    def test_run_missing_vocab_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1000})

    # 型が違う時（bool）は整数として扱わず ValueError にする
    def test_run_bool_vocab_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"vocab": bad})

    # 型が違う時（str・None・list）は ValueError にする
    def test_run_non_int_vocab_raises_value_error(self):
        for bad in ("1000", None, [1000]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"vocab": bad})

    # 型が違う時（float）は int の引数として ValueError にする
    def test_run_float_vocab_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"vocab": 1000.0})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"vocab": 1000}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 省略: params を省略すると空の dict とみなされ、vocab が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda vocab: True):
            out = wire.run({"vocab": 1000})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"vocab": 0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーは neo の引数に無いので無視され、結果は変わらない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"vocab": 1000, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_vocab_check_op")


if __name__ == "__main__":
    unittest.main()
