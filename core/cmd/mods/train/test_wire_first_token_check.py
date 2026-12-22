# wire_first_token_check の試験（unittest）。正常系（上限以下・超過）、境界（上限ちょうど・上限+1）、範囲外（負の値・limit_ms が 0）、必須キー欠落、型違い（文字列・小数・bool）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、余分なキーの無視、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_first_token_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以下の時に ok が True で problems が空になることを確かめる","上限を超える時に ok が False で「応答が遅い」の問題になることを確かめる","上限ちょうどは ok、上限+1 は問題になる境界を確かめる","first_token_ms が負、limit_ms が 0 の時に neo 側の ValueError になることを確かめる","必須キー（first_token_ms・limit_ms）が無い時に ValueError になることを確かめる","型が違う時（文字列・小数・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","余分なキーが無視されることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_first_token_check as wire


class TestWireFirstTokenCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 上限より小さい時は ok が True で problems が空になる
    def test_run_ok_when_under_limit(self):
        result = wire.run({"first_token_ms": 100, "limit_ms": 500})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 上限を超えると ok が False で「応答が遅い」の問題になる
    def test_run_problem_when_over_limit(self):
        result = wire.run({"first_token_ms": 900, "limit_ms": 500})
        self.assertEqual(result, {"ok": False, "problems": ["応答が遅い"]})

    # 境界: 上限ちょうどは ok になる
    def test_run_boundary_equal_is_ok(self):
        result = wire.run({"first_token_ms": 500, "limit_ms": 500})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限+1 は問題になる
    def test_run_boundary_one_over_is_problem(self):
        result = wire.run({"first_token_ms": 501, "limit_ms": 500})
        self.assertEqual(result["ok"], False)

    # 境界: first_token_ms が 0 の時は ok になる
    def test_run_zero_first_token_is_ok(self):
        result = wire.run({"first_token_ms": 0, "limit_ms": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: first_token_ms が負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_first_token_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"first_token_ms": -1, "limit_ms": 500})

    # 範囲外: limit_ms が 0 の時は neo 側の ValueError がそのまま出る
    def test_run_zero_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"first_token_ms": 10, "limit_ms": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（first_token_ms）が無い時は ValueError にする
    def test_run_missing_first_token_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit_ms": 500})

    # 必須キー（limit_ms）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"first_token_ms": 10})

    # 型が違う時（文字列・小数）は ValueError にする
    def test_run_non_int_values_raise_value_error(self):
        for bad in ("100", 1.5, None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"first_token_ms": bad, "limit_ms": 500})

    # 型が違う時（bool）は整数の型違いとして ValueError にする
    def test_run_bool_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"first_token_ms": True, "limit_ms": 500})
        with self.assertRaises(ValueError):
            wire.run({"first_token_ms": 10, "limit_ms": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"first_token_ms": 10, "limit_ms": 500}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda first_token_ms, limit_ms: True):
            out = wire.run({"first_token_ms": 10, "limit_ms": 500})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"first_token_ms": 900, "limit_ms": 500}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーは無視され、関数の引数だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"first_token_ms": 10, "limit_ms": 500, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_first_token_check_op")


if __name__ == "__main__":
    unittest.main()
