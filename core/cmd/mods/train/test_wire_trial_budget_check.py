# wire_trial_budget_check の試験（unittest）。正常系（上限内・上限ちょうど・上限超過）、境界（試行 0 回）、範囲外（負の試行回数・上限 0）、必須キー欠落、型違い（float・文字列・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_trial_budget_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限内なら ok が True で problems が空になることを確かめる","上限ちょうどは ok が True になることを確かめる","上限超過なら ok が False で problems に「試行の上限超過」が入ることを確かめる","試行回数 0 回が正常に通ることを確かめる","試行回数が負、または上限が 0 以下の時に neo 側の ValueError になることを確かめる","必須キー（trials・limit）が無い時に ValueError になることを確かめる","型が違う時（float・文字列・bool・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_trial_budget_check as wire


class TestWireTrialBudgetCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 試行回数が上限内なら ok が True で problems が空の dict を返す
    def test_run_ok_within_limit(self):
        result = wire.run({"trials": 2, "limit": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 試行回数が上限ちょうどなら ok が True になる
    def test_run_ok_at_limit_boundary(self):
        result = wire.run({"trials": 5, "limit": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 試行回数 0 回は正常に通る
    def test_run_zero_trials_is_ok(self):
        result = wire.run({"trials": 0, "limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 試行回数が上限を超えると ok が False で「試行の上限超過」を一件返す
    def test_run_over_limit_reports_one_problem(self):
        result = wire.run({"trials": 6, "limit": 5})
        self.assertEqual(result, {"ok": False, "problems": ["試行の上限超過"]})

    # 範囲外: 試行回数が負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_trials_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"trials": -1, "limit": 3})

    # 範囲外: 上限が 0 の時は neo 側の ValueError がそのまま出る
    def test_run_zero_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"trials": 1, "limit": 0})

    # 省略: params を省略すると空の dict とみなされ、trials が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（trials）が無い時は ValueError にする
    def test_run_missing_trials_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 3})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"trials": 1})

    # 型が違う時（bool を trials に渡す）は ValueError にする（bool は整数として扱わない）
    def test_run_bool_trials_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"trials": True, "limit": 3})

    # 型が違う時（bool を limit に渡す）は ValueError にする
    def test_run_bool_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"trials": 1, "limit": False})

    # 型が違う時（float・文字列・None）は ValueError にする
    def test_run_non_int_values_raise_value_error(self):
        for bad in (1.5, "3", None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"trials": bad, "limit": 3})
                with self.assertRaises(ValueError):
                    wire.run({"trials": 1, "limit": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"trials": 1, "limit": 3}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda trials, limit: True):
            out = wire.run({"trials": 1, "limit": 3})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"trials": 6, "limit": 5, "extra": "keep"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーは無視され、neo に渡る引数は trials と limit だけになる
    def test_run_ignores_extra_keys(self):
        # 引数の型ヒントを読むため、Mock ではなく実際の関数で受けて引数を記録する
        seen = []

        def fake(trials: int, limit: int) -> dict:
            seen.append((trials, limit))
            return {"ok": True, "problems": []}

        with mock.patch.object(wire, "_TARGET", fake):
            wire.run({"trials": 1, "limit": 3, "extra": 9})
        self.assertEqual(seen, [(1, 3)])

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_trial_budget_check_op")


if __name__ == "__main__":
    unittest.main()
