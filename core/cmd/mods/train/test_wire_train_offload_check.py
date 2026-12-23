# wire_train_offload_check の試験（unittest）。正常系（none・cpu・disk の ok）、範囲外（未定義の方式の問題あり）、空文字、必須キー欠落、型違い（数・bool・None・list）、bool の型違い、params の型違い（省略・None・list）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_train_offload_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["定義された方式（none・cpu・disk）で ok が True になることを確かめる","定義外の方式で ok が False と問題の一覧になることを確かめる","空文字の方式が定義外の問題になることを確かめる","必須キー（mode）が無い時に ValueError になることを確かめる","型が違う時（数・None・list・bool）に ValueError になることを確かめる","params が省略された時に ValueError になることを確かめる（mode が無いため）","params が None や list の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_train_offload_check as wire


class TestWireTrainOffloadCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: none は定義の中なので ok が True で problems は空
    def test_run_none_mode_is_ok(self):
        result = wire.run({"mode": "none"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: cpu と disk も定義の中なので ok が True
    def test_run_cpu_and_disk_modes_are_ok(self):
        for mode in ("cpu", "disk"):
            with self.subTest(mode=mode):
                self.assertEqual(wire.run({"mode": mode}), {"ok": True, "problems": []})

    # 範囲外: 定義にない方式は ok が False になり、問題が一件入る
    def test_run_unknown_mode_reports_one_problem(self):
        result = wire.run({"mode": "gpu"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 空文字の方式は定義外として問題になる（ValueError にはしない）
    def test_run_empty_string_mode_reports_problem(self):
        result = wire.run({"mode": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 大文字の方式は定義と一致しないため問題になる
    def test_run_mode_is_case_sensitive(self):
        result = wire.run({"mode": "CPU"})
        self.assertFalse(result["ok"])

    # 必須キー（mode）が無い時は ValueError にする
    def test_run_missing_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "cpu"})

    # 省略: params を省略すると空の dict とみなされ、mode が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（str でない値）は neo 側の TypeError ではなく ValueError にする
    def test_run_non_str_mode_raises_value_error(self):
        for bad in (1, 1.5, None, ["cpu"], {"m": "cpu"}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"mode": bad})

    # 型が違う時（bool）は str の型違いとして ValueError にする
    def test_run_bool_mode_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"mode": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["cpu"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda mode: "検査済み"):
            out = wire.run({"mode": "cpu"})
        self.assertEqual(out, {"result": "検査済み"})

    # 余分なキーは読まれず、結果に影響しない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"mode": "disk", "extra": 123})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"mode": "gpu", "extra": ["x"]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_train_offload_check_op")


if __name__ == "__main__":
    unittest.main()
