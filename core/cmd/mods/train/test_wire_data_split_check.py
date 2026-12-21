# wire_data_split_check の試験（unittest）。正常系（合計が 1.0 の ok・合計が違う problems）、境界（誤差内の合計・整数の割合）、範囲外（負・非有限の値の ValueError）、必須キー欠落、型違い（文字列・bool・None）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_split_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["合計が 1.0 の時に ok が True で problems が空になることを確かめる","合計が 1.0 から外れる時に problems に一件入ることを確かめる","合計の誤差が 1e-6 以内なら ok になることを確かめる","整数の割合（1, 0, 0）を数値として受け付けることを確かめる","負や非有限の値が neo 側の ValueError になることを確かめる","必須キー（train・valid・test）が無い時に ValueError になることを確かめる","型が違う時（文字列・bool・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_split_check as wire


class TestWireDataSplitCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 合計が 1.0 なら ok が True で problems が空の結果を返す
    def test_run_returns_ok_when_total_is_one(self):
        result = wire.run({"train": 0.8, "valid": 0.1, "test": 0.1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 合計が 1.0 から外れる時は「割合の合計が 1 ではない」を一件入れる
    def test_run_reports_problem_when_total_is_not_one(self):
        result = wire.run({"train": 0.5, "valid": 0.1, "test": 0.1})
        self.assertEqual(result, {"ok": False, "problems": ["割合の合計が 1 ではない"]})

    # 境界: 合計の誤差が 1e-6 以内なら ok になる
    def test_run_accepts_total_within_tolerance(self):
        result = wire.run({"train": 0.7, "valid": 0.2, "test": 0.1 + 5e-7})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 境界: 誤差が 1e-6 を超えると ok にならない
    def test_run_rejects_total_outside_tolerance(self):
        result = wire.run({"train": 0.7, "valid": 0.2, "test": 0.1 + 1e-5})
        self.assertFalse(result["ok"])

    # 境界: 整数の割合（1, 0, 0）は数値として受け付けて ok になる
    def test_run_accepts_integer_ratios(self):
        result = wire.run({"train": 1, "valid": 0, "test": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 負の値は neo 側の ValueError がそのまま出る
    def test_run_negative_ratio_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"train": -0.5, "valid": 1.0, "test": 0.5})

    # 範囲外: NaN や無限大は neo 側の ValueError がそのまま出る
    def test_run_non_finite_ratio_raises_value_error(self):
        for bad in (float("nan"), float("inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"train": bad, "valid": 0.5, "test": 0.5})

    # 省略: params を省略すると空の dict とみなされ、train が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（train・valid・test のどれか）が無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        for params in (
            {"valid": 0.5, "test": 0.5},
            {"train": 0.5, "test": 0.5},
            {"train": 0.5, "valid": 0.5},
        ):
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型違い: 数値でない値（文字列・None・リスト）は ValueError にする
    def test_run_non_number_ratio_raises_value_error(self):
        for bad in ("0.5", None, [0.5]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"train": bad, "valid": 0.25, "test": 0.25})

    # 型違い: bool は数値として扱わず ValueError にする
    def test_run_bool_ratio_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"train": bad, "valid": 0.5, "test": 0.5})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"train": 1.0, "valid": 0.0, "test": 0.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda train, valid, test: True):
            out = wire.run({"train": 0.5, "valid": 0.25, "test": 0.25})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"train": 0.5, "valid": 0.1, "test": 0.1}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_split_check_op")


if __name__ == "__main__":
    unittest.main()
