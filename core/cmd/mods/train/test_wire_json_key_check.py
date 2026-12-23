# wire_json_key_check の試験（unittest）。正常系（書式が合う・合わない）、空のキー、長さの上限、先頭文字と使える文字の問題、必須キー欠落、型違い（key が str でない・bool）、params の型違い（list・None）、dict 以外の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_json_key_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["合格のキーで ok が True と空の problems になることを確かめる","不合格のキーで ok が False と問題の一覧になることを確かめる","空のキーが空の問題 1 件になることを確かめる","長さの上限超過・先頭文字・使えない文字の問題を確かめる","必須キー（key）が無い時に ValueError になることを確かめる","key が str でない時（数値・bool・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_json_key_check as wire


class TestWireJsonKeyCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 書式が合うキーは ok が True で problems が空になる
    def test_run_valid_key_is_ok(self):
        result = wire.run({"key": "user_name2"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 先頭が数字のキーは先頭の問題が 1 件返り、ok が False になる
    def test_run_leading_digit_reports_problem(self):
        result = wire.run({"key": "1abc"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["英小文字で始めてください"])

    # 範囲外: 大文字を含むキーは使える文字の問題が返る
    def test_run_uppercase_reports_bad_char(self):
        result = wire.run({"key": "Abc"})
        self.assertFalse(result["ok"])
        self.assertIn("英小文字・数字・アンダースコアのみ使えます", result["problems"])

    # 境界: 空のキーは空の問題 1 件だけになり、他の問題は重ならない
    def test_run_empty_key_gives_single_problem(self):
        result = wire.run({"key": ""})
        self.assertEqual(result, {"ok": False, "problems": ["空のキーは使えません"]})

    # 境界: 40 文字ちょうどは長さの問題にならず合格、41 文字は長さの問題になる
    def test_run_length_boundary(self):
        ok_result = wire.run({"key": "a" * 40})
        self.assertTrue(ok_result["ok"])
        long_result = wire.run({"key": "a" * 41})
        self.assertFalse(long_result["ok"])
        self.assertEqual(len(long_result["problems"]), 1)
        self.assertIn("41 文字", long_result["problems"][0])

    # 範囲外: 空白や改行を含むキーは使える文字の問題になる
    def test_run_whitespace_and_newline_are_bad_chars(self):
        for bad in ("a b", "a\nb"):
            with self.subTest(bad=bad):
                result = wire.run({"key": bad})
                self.assertFalse(result["ok"])
                self.assertIn("英小文字・数字・アンダースコアのみ使えます", result["problems"])

    # 範囲外: 複数の問題が同時にある時は、問題の数だけ一覧に入る
    def test_run_multiple_problems_listed_together(self):
        result = wire.run({"key": "1A" + "b" * 40})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 3)

    # 必須キー（key）が無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "abc"})

    # 省略: params を省略すると空の dict とみなされ、key が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（key が str でない）は ValueError にする
    def test_run_non_str_key_raises_value_error(self):
        for bad in (1, 1.5, None, ["abc"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"key": bad})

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
        with mock.patch.object(wire, "_TARGET", lambda key: True):
            out = wire.run({"key": "abc"})
        self.assertEqual(out, {"result": True})

    # 余分なキーは無視され、key だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"key": "abc", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"key": "1Ab c"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_json_key_check_op")


if __name__ == "__main__":
    unittest.main()
