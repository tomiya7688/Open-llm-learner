# wire_dataset_dup_rate_check の試験（unittest）。正常系（重複が少ない・境界 0.1・重複が多い）、範囲外（0 未満・1 超過・有限でない値）、必須キー欠落、型違い（bool・文字列・None・int）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_dataset_dup_rate_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["重複の割合が 0.1 以下の時に ok が True で problems が空になることを確かめる","重複の割合が 0.1 を超える時に ok が False で問題「重複が多い」になることを確かめる","範囲外（0 未満・1 超過・有限でない値）の時に ValueError になることを確かめる","必須キー（dup_rate）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・None・int）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_dataset_dup_rate_check as wire


class TestWireDatasetDupRateCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 重複の割合が 0 なら問題なし（ok が True で problems が空）
    def test_run_zero_rate_is_ok(self):
        result = wire.run({"dup_rate": 0.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 重複の割合がちょうど 0.1 なら問題なし
    def test_run_boundary_rate_is_ok(self):
        result = wire.run({"dup_rate": 0.1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 重複の割合が 0.1 を超えると ok が False になり「重複が多い」が入る
    def test_run_rate_above_threshold_reports_problem(self):
        result = wire.run({"dup_rate": 0.11})
        self.assertEqual(result, {"ok": False, "problems": ["重複が多い"]})

    # 境界: 重複の割合が 1 の時も問題として返る（範囲の上限）
    def test_run_upper_bound_reports_problem(self):
        result = wire.run({"dup_rate": 1.0})
        self.assertEqual(result, {"ok": False, "problems": ["重複が多い"]})

    # 整数の 0 は float の型ヒントに合わないため ValueError にする（ラッパーの型検査）
    def test_run_int_rate_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"dup_rate": 0})

    # 範囲外: 0 未満・1 超過・有限でない値は neo 側の ValueError がそのまま出る
    def test_run_out_of_range_raises_value_error(self):
        for bad in (-0.1, 1.5, float("nan"), float("inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"dup_rate": bad})

    # 省略: params を省略すると空の dict とみなされ、dup_rate が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（dup_rate）が無い時は ValueError にする
    def test_run_missing_dup_rate_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.5})

    # 型が違う時（bool・文字列・None）は ValueError にする（bool は数値として扱わない）
    def test_run_wrong_type_raises_value_error(self):
        for bad in (True, False, "0.5", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"dup_rate": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"dup_rate": 0.5}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda dup_rate: True):
            out = wire.run({"dup_rate": 0.5})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"dup_rate": 0.5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーがあっても無視され、関数に渡されない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"dup_rate": 0.05, "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 既定値を持つ引数は無くても良いが、この操作の引数は必須なので空の dict は ValueError になる
    def test_run_empty_dict_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 結果の problems は新しい一覧として返り、呼び出しごとに独立している
    def test_run_returns_fresh_problem_list(self):
        first = wire.run({"dup_rate": 0.5})
        first["problems"].append("x")
        second = wire.run({"dup_rate": 0.5})
        self.assertEqual(second, {"ok": False, "problems": ["重複が多い"]})

    # 0 と 0.1 の間の小さな値は問題なし（境界の手前）
    def test_run_just_below_threshold_is_ok(self):
        result = wire.run({"dup_rate": 0.09})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_dataset_dup_rate_check_op")


if __name__ == "__main__":
    unittest.main()
