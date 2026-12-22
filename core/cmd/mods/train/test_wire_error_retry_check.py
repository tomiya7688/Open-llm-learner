# wire_error_retry_check の試験（unittest）。正常系（上限未満・上限到達）、境界（上限の一つ手前と上限ちょうど）、範囲外（負の回数・limit が 0）、必須キー欠落、型違い（bool・float・文字列）、params の型違い（list・None）、省略、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_error_retry_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["回数が上限未満の時に ok が True で problems が空になることを確かめる","回数が上限に達した時に ok が False で上限到達の問題が一件になることを確かめる","上限の一つ手前は ok、上限ちょうどは問題になる境界を確かめる","負の回数と limit が 0 の時に neo 側の ValueError になることを確かめる","必須キー（retry_count・limit）が無い時に ValueError になることを確かめる","型が違う時（bool・float・文字列）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると必須キー欠落で ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_error_retry_check as wire


class TestWireErrorRetryCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 回数が上限未満なら ok が True で problems が空の dict を返す
    def test_run_returns_ok_when_below_limit(self):
        result = wire.run({"retry_count": 0, "limit": 3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 回数が上限に達していれば ok が False で上限到達の問題が一件になる
    def test_run_reports_limit_reached(self):
        result = wire.run({"retry_count": 3, "limit": 3})
        self.assertEqual(result, {"ok": False, "problems": ["再試行の上限に達した"]})

    # 境界: 上限の一つ手前（limit - 1）は ok になる
    def test_run_boundary_one_below_limit_is_ok(self):
        result = wire.run({"retry_count": 4, "limit": 5})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 境界: 回数が 0 で上限が 1 の時は ok になる（最小の組み合わせ）
    def test_run_minimum_values_are_ok(self):
        result = wire.run({"retry_count": 0, "limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 回数が上限を超えても問題として返す
    def test_run_count_above_limit_is_reported(self):
        result = wire.run({"retry_count": 10, "limit": 2})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["再試行の上限に達した"])

    # 範囲外: 回数が負の時は neo 側の ValueError になる
    def test_run_negative_retry_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"retry_count": -1, "limit": 3})

    # 範囲外: limit が 0 の時は neo 側の ValueError になる
    def test_run_zero_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"retry_count": 0, "limit": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（retry_count）が無い時は ValueError にする
    def test_run_missing_retry_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 3})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"retry_count": 1})

    # 型が違う時（bool）は、int の部分型でも ValueError にする
    def test_run_bool_values_raise_value_error(self):
        for params in ({"retry_count": True, "limit": 3}, {"retry_count": 0, "limit": False}):
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型が違う時（float や文字列）は ValueError にする
    def test_run_non_int_values_raise_value_error(self):
        for params in (
            {"retry_count": 1.0, "limit": 3},
            {"retry_count": 0, "limit": 3.5},
            {"retry_count": "1", "limit": 3},
            {"retry_count": 0, "limit": None},
        ):
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0, 3])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda retry_count, limit: True):
            out = wire.run({"retry_count": 0, "limit": 1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"retry_count": 3, "limit": 3}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_error_retry_check_op")


if __name__ == "__main__":
    unittest.main()
