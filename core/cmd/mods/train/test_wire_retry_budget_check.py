# wire_retry_budget_check の試験（unittest）。正常系（上限未満・上限到達）、境界（試行回数0・上限1）、範囲外（負の試行回数・上限0）、必須キー欠落、型違い（bool・文字列・float）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_retry_budget_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["試行回数が上限未満の時に ok が True になることを確かめる","試行回数が上限に達した時に ok が False と問題の一覧になることを確かめる","試行回数 0 と上限 1 の境界を確かめる","負の試行回数と上限 0 が neo 側の ValueError になることを確かめる","必須キー（attempts・limit）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・float）に ValueError になることを確かめる","int を float の引数として扱えることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_retry_budget_check as wire


class TestWireRetryBudgetCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 試行回数が上限未満なら ok が True で problems が空の結果を返す
    def test_run_returns_ok_when_under_limit(self):
        result = wire.run({"attempts": 2, "limit": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 試行回数が上限に達したら ok が False と上限到達の問題を返す
    def test_run_reports_problem_when_limit_reached(self):
        result = wire.run({"attempts": 5, "limit": 5})
        self.assertEqual(result, {"ok": False, "problems": ["再試行の上限に達した"]})

    # 境界: 試行回数 0 で上限 1 なら、まだ再試行できるので ok が True になる
    def test_run_zero_attempts_with_limit_one_is_ok(self):
        result = wire.run({"attempts": 0, "limit": 1})
        self.assertTrue(result["ok"])

    # 境界: 試行回数 1 で上限 1 なら、上限に達しているので ok が False になる
    def test_run_one_attempt_with_limit_one_is_over(self):
        result = wire.run({"attempts": 1, "limit": 1})
        self.assertFalse(result["ok"])

    # 範囲外: 試行回数が負なら neo 側の ValueError がそのまま出る
    def test_run_negative_attempts_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"attempts": -1, "limit": 3})

    # 範囲外: 上限が 0 なら neo 側の ValueError がそのまま出る
    def test_run_limit_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"attempts": 0, "limit": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（attempts）が無い時は ValueError にする
    def test_run_missing_attempts_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 3})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"attempts": 1})

    # 型が違う時（bool）は整数の引数として ValueError にする
    def test_run_bool_values_raise_value_error(self):
        for params in ({"attempts": True, "limit": 3}, {"attempts": 1, "limit": False}):
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型が違う時（文字列や float）は int の引数として ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for params in (
            {"attempts": "1", "limit": 3},
            {"attempts": 1, "limit": "3"},
            {"attempts": 1.5, "limit": 3},
            {"attempts": 1, "limit": None},
        ):
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # float の引数には int を受け入れ、bool は型違いとして ValueError にする（型ヒントを持つ仮の関数で確かめる）
    def test_build_kwargs_float_slot_accepts_int_and_rejects_bool(self):
        def fake(x: float) -> dict:
            return {}

        with mock.patch.object(wire, "_TARGET", fake):
            self.assertEqual(wire._build_kwargs({"x": 1}), {"x": 1})
            with self.assertRaises(ValueError):
                wire._build_kwargs({"x": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"attempts": 1, "limit": 3}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda attempts, limit: True):
            out = wire.run({"attempts": 1, "limit": 3})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"attempts": 4, "limit": 4}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_retry_budget_check_op")


if __name__ == "__main__":
    unittest.main()
