# wire_default_check の試験（unittest）。省略時と空の dict の正常系、既定の検査結果の形と ok の整合、problems の書式、非 dict の params の TypeError（list・None・bool・str）、余分なキーの無視、戻り値の包み（dict はそのまま、非 dict は {"result": 値}）、neo 関数の呼び出し回数、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_default_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["params の省略と空の dict で同じ結果になることを確かめる","結果が ok と problems を持ち、ok が problems の有無と一致することを確かめる","problems が「<階層名>: <問題>」の形の文字列であることを確かめる","dict 以外の params（list・None・bool・str）で TypeError になることを確かめる","余分なキーが結果に影響しないことを確かめる","戻り値が dict ならそのまま返し、dict 以外なら {\"result\": 値} に包むことを確かめる","neo 関数が引数なしで一度だけ呼ばれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_default_check as wire


class TestWireDefaultCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 省略: params を省略しても正常に結果の dict が返る（引数が無い操作のため ValueError にならない）
    def test_run_without_params_returns_dict(self):
        result = wire.run()
        self.assertIsInstance(result, dict)
        self.assertIn("ok", result)
        self.assertIn("problems", result)

    # 空の dict を渡した時は、省略した時と同じ結果になる
    def test_run_empty_dict_equals_omitted(self):
        self.assertEqual(wire.run({}), wire.run())

    # 正常系: 結果は neo 側の check_defaults の戻り値と一致する（dict はそのまま返る）
    def test_run_returns_check_defaults_result(self):
        from neo_default_check import check_defaults

        self.assertEqual(wire.run(), check_defaults())

    # 整合: ok は problems が空の時だけ True になる
    def test_run_ok_matches_problems_emptiness(self):
        result = wire.run()
        self.assertIs(result["ok"], len(result["problems"]) == 0)

    # 書式: problems の各要素は「<階層名>: <問題>」の形の文字列である
    def test_run_problems_have_tier_prefix(self):
        tiers = ("cpu_only", "gpu_low", "gpu_mid", "gpu_high")
        for problem in wire.run()["problems"]:
            with self.subTest(problem=problem):
                self.assertIsInstance(problem, str)
                self.assertTrue(any(problem.startswith(t + ": ") for t in tiers))

    # 範囲外: params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{}])

    # 範囲外: params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 範囲外: params が str や bool の時も TypeError にする
    def test_run_scalar_params_raises_type_error(self):
        for bad in ("defaults", True, 0):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    wire.run(bad)

    # 境界: 引数の無い操作なので、余分なキーは無視され結果は変わらない
    def test_run_ignores_extra_keys(self):
        self.assertEqual(wire.run({"unused": 1, "other": "x"}), wire.run())

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda: [1, 2]):
            out = wire.run({})
        self.assertEqual(out, {"result": [1, 2]})

    # 戻り値が bool の時も {"result": 値} に包む
    def test_run_wraps_bool_result(self):
        with mock.patch.object(wire, "_TARGET", lambda: True):
            out = wire.run()
        self.assertEqual(out, {"result": True})

    # 戻り値が dict の時はそのまま返し、包まない（差し替えで確かめる）
    def test_run_passes_dict_result_unchanged(self):
        expected = {"ok": True, "problems": []}
        with mock.patch.object(wire, "_TARGET", lambda: expected):
            out = wire.run()
        self.assertIs(out, expected)

    # neo 関数は引数なしで一度だけ呼ばれる
    def test_run_calls_target_once_without_args(self):
        calls = []

        def spy():
            calls.append(())
            return {"ok": True, "problems": []}

        with mock.patch.object(wire, "_TARGET", spy):
            wire.run({"ignored": 1})
        self.assertEqual(calls, [()])

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"ignored": [1, 2], "k": "v"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_default_check_op")


if __name__ == "__main__":
    unittest.main()
