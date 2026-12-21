# wire_cpu_threads_check の試験（unittest）。正常系（範囲内）、境界（1 と 128）、範囲外（0 と 129）、必須キー欠落、型違い（bool・文字列・小数）、params の型違い（list・None）、省略、非 dict の結果の包み、余分なキーの無視、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_cpu_threads_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の threads で ok が True と問題なしの dict になることを確かめる","境界の 1 と 128 が ok になることを確かめる","範囲外の 0 と 129 が ok が False と一件の問題になることを確かめる","threads が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・小数）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると threads 欠落で ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","余分なキーは無視されることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_cpu_threads_check as wire


class TestWireCpuThreadsCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内（8）なら ok が True で問題が空の dict を返す
    def test_run_in_range_is_ok(self):
        result = wire.run({"threads": 8})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限の 1 は ok になる
    def test_run_lower_bound_is_ok(self):
        self.assertEqual(wire.run({"threads": 1}), {"ok": True, "problems": []})

    # 境界: 上限の 128 は ok になる
    def test_run_upper_bound_is_ok(self):
        self.assertEqual(wire.run({"threads": 128}), {"ok": True, "problems": []})

    # 範囲外: 下限より小さい 0 は ok が False で問題が一件になる
    def test_run_below_range_lists_problem(self):
        result = wire.run({"threads": 0})
        self.assertEqual(result, {"ok": False, "problems": ["スレッド数が範囲外"]})

    # 範囲外: 上限より大きい 129 は ok が False で問題が一件になる
    def test_run_above_range_lists_problem(self):
        result = wire.run({"threads": 129})
        self.assertEqual(result, {"ok": False, "problems": ["スレッド数が範囲外"]})

    # 必須キー（threads）が無い時は ValueError にする
    def test_run_missing_threads_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 4})

    # 型が違う時（bool を含む）は ValueError にする
    def test_run_bool_threads_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"threads": bad})

    # 型が違う時（文字列・小数・None）は ValueError にする
    def test_run_wrong_type_threads_raises_value_error(self):
        for bad in ("8", 8.0, None, [8]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"threads": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"threads": 8}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 省略: params を省略すると空の dict とみなされ、threads が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda threads: True):
            out = wire.run({"threads": 8})
        self.assertEqual(out, {"result": True})

    # 余分なキーは関数の引数ではないので無視される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"threads": 4, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"threads": 200}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_cpu_threads_check_op")


if __name__ == "__main__":
    unittest.main()
