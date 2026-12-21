# wire_cpu_share_check の試験（unittest）。範囲内・範囲外の正常系、必須キー欠落、型違い（bool・float・文字列・None）、params の型違い（省略・list・None）、非 dict の結果の包み、params が変更されないこと、余分なキーの無視、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_cpu_share_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限が 1 と 100 の時に ok が True になることを確かめる","上限が範囲外の時に ok が False と問題の一覧になることを確かめる","必須キー（limit）が無い時に ValueError になることを確かめる","型が違う時（bool・float・文字列・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略した時は limit が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","余分なキーが無視されることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_cpu_share_check as wire


class TestWireCpuShareCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 境界: 上限が下限 1 の時は範囲内なので ok が True になり、問題は空になる
    def test_run_accepts_lower_bound(self):
        result = wire.run({"limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限が上限 100 の時は範囲内なので ok が True になる
    def test_run_accepts_upper_bound(self):
        result = wire.run({"limit": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 上限が 0 の時は ok が False になり、範囲外の問題が一件入る
    def test_run_rejects_zero_as_problem(self):
        result = wire.run({"limit": 0})
        self.assertEqual(result, {"ok": False, "problems": ["CPU 上限の範囲外"]})

    # 範囲外: 上限が 101 の時も ok が False になり、問題が一件入る
    def test_run_rejects_above_upper_bound_as_problem(self):
        result = wire.run({"limit": 101})
        self.assertEqual(result, {"ok": False, "problems": ["CPU 上限の範囲外"]})

    # 範囲外: 負の上限も問題として返り、例外にはならない
    def test_run_negative_limit_is_problem_not_exception(self):
        result = wire.run({"limit": -5})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["CPU 上限の範囲外"])

    # 省略: params を省略すると空の dict とみなされ、limit が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 10})

    # 型が違う時（bool）は整数として扱わず ValueError にする
    def test_run_bool_limit_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"limit": bad})

    # 型が違う時（float・文字列・None・list）は ValueError にする
    def test_run_non_int_limit_raises_value_error(self):
        for bad in (1.5, "10", None, [10]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"limit": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"limit": 10}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda limit: True):
            out = wire.run({"limit": 10})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"limit": 50}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーは関数の引数に無いので無視され、結果は通常どおりになる
    def test_run_ignores_extra_keys(self):
        result = wire.run({"limit": 50, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_cpu_share_check_op")


if __name__ == "__main__":
    unittest.main()
