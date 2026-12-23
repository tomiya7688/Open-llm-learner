# wire_name_length_check の試験（unittest）。正常系（範囲内・境界）、範囲外・空白の問題、必須キー欠落、型違い、params の型違い、省略時の扱い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_name_length_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["1〜64 文字の範囲内で ok が True になることを確かめる","範囲外（0 文字・65 文字）で問題が一件になることを確かめる","前後の空白で問題になることを確かめる","範囲外と空白が同時の時に問題が二件になることを確かめる","必須キー（name）が無い時と、params を省略した時に ValueError になることを確かめる","型が違う時（int・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_name_length_check as wire


class TestWireNameLengthCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の名前は ok が True、problems が空、length が文字数になる
    def test_run_returns_ok_for_valid_name(self):
        result = wire.run({"name": "abc"})
        self.assertEqual(result, {"ok": True, "length": 3, "problems": []})

    # 境界: 下限の 1 文字は ok になる
    def test_run_accepts_minimum_length(self):
        result = wire.run({"name": "a"})
        self.assertTrue(result["ok"])
        self.assertEqual(result["length"], 1)

    # 境界: 上限の 64 文字は ok になる
    def test_run_accepts_maximum_length(self):
        result = wire.run({"name": "a" * 64})
        self.assertTrue(result["ok"])
        self.assertEqual(result["length"], 64)

    # 範囲外: 空文字（0 文字）は範囲外の問題が一件になる
    def test_run_empty_name_reports_range_problem(self):
        result = wire.run({"name": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(result["length"], 0)
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 65 文字は範囲外の問題が一件になる
    def test_run_over_maximum_length_reports_range_problem(self):
        result = wire.run({"name": "a" * 65})
        self.assertFalse(result["ok"])
        self.assertEqual(result["length"], 65)
        self.assertEqual(len(result["problems"]), 1)

    # 文字数はバイト数ではなく文字数で数える（日本語 64 文字は ok）
    def test_run_counts_characters_not_bytes(self):
        result = wire.run({"name": "あ" * 64})
        self.assertTrue(result["ok"])
        self.assertEqual(result["length"], 64)

    # 空白: 前に空白があると空白の問題が一件になる
    def test_run_leading_space_reports_whitespace_problem(self):
        result = wire.run({"name": " abc"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 空白: 後ろに空白があると空白の問題が一件になる
    def test_run_trailing_space_reports_whitespace_problem(self):
        result = wire.run({"name": "abc "})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外と空白が同時なら、問題が二件になり順序は範囲外が先
    def test_run_range_and_whitespace_report_two_problems(self):
        result = wire.run({"name": " " * 65})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)
        self.assertIn("1〜64", result["problems"][0])

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "abc"})

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（int）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 型が違う時（bool）は ValueError にする（bool は str ではない）
    def test_run_bool_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"name": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["abc"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "abc"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": " abc "}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_name_length_check_op")


if __name__ == "__main__":
    unittest.main()
