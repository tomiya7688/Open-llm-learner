# wire_dropout_range_check の試験（unittest）。正常系（範囲内・境界）、範囲外、int の受け入れ、bool・文字列・None の型違い、必須キー欠落、省略と None の区別、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_dropout_range_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の rate で ok が True になることを確かめる","境界の 0.0 と 0.5 が ok になることを確かめる","範囲外の rate で problems が一件になることを確かめる","int の rate を受け付けることを確かめる","bool・文字列・None の rate は ValueError にすることを確かめる","rate が無い時は ValueError にすることを確かめる","NaN と無限大は neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_dropout_range_check as wire


class TestWireDropoutRangeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の rate なら ok が True で problems が空の dict を返す
    def test_run_returns_ok_for_in_range_rate(self):
        result = wire.run({"rate": 0.3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 0.0 は範囲内なので ok が True になる
    def test_run_lower_bound_is_ok(self):
        self.assertEqual(wire.run({"rate": 0.0}), {"ok": True, "problems": []})

    # 境界: 上限 0.5 は範囲内なので ok が True になる
    def test_run_upper_bound_is_ok(self):
        self.assertEqual(wire.run({"rate": 0.5}), {"ok": True, "problems": []})

    # 範囲外: 0.5 を超える rate は問題が一件の ok が False になる
    def test_run_out_of_range_lists_one_problem(self):
        result = wire.run({"rate": 0.7})
        self.assertEqual(result, {"ok": False, "problems": ["ドロップアウト率の範囲外"]})

    # 範囲外: 負の rate も問題が一件になる
    def test_run_negative_rate_is_out_of_range(self):
        result = wire.run({"rate": -0.1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # int の rate（0 と 1）は float の引数として受け付ける
    def test_run_accepts_int_rate(self):
        self.assertEqual(wire.run({"rate": 0}), {"ok": True, "problems": []})
        self.assertEqual(wire.run({"rate": 1}), {"ok": False, "problems": ["ドロップアウト率の範囲外"]})

    # 型が違う時（bool）は ValueError にする（True は 1 として扱わない）
    def test_run_bool_rate_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"rate": bad})

    # 型が違う時（文字列・None・リスト）は ValueError にする
    def test_run_non_numeric_rate_raises_value_error(self):
        for bad in ("0.3", None, [0.3]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"rate": bad})

    # 必須キー（rate）が無い時は ValueError にする
    def test_run_missing_rate_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.3})

    # 省略: params を省略すると空の dict とみなされ、rate が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 値が有限でない時（NaN と無限大）は neo 側の ValueError がそのまま出る
    def test_run_non_finite_rate_raises_value_error(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"rate": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"rate": 0.3}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda rate: True):
            out = wire.run({"rate": 0.3})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"rate": 0.7}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_dropout_range_check_op")


if __name__ == "__main__":
    unittest.main()
