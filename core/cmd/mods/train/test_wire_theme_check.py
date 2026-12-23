# wire_theme_check の試験（unittest）。正常系（light・dark・system）、範囲外（大文字違い・空文字・未知の値）、異常系（必須キー欠落、型違い）、params の型違い（list・None）、省略時、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_theme_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["許可された値（light・dark・system）が ok True になることを確かめる","大文字違い・空文字・未知の値が ok False と問題の一覧になることを確かめる","必須キー（theme）が無い時に ValueError になることを確かめる","型が違う時（None・数値・bool・list）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると theme が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","余分なキーは無視されることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_theme_check as wire


class TestWireThemeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: light は問題なしの ok True を返す
    def test_run_accepts_light(self):
        result = wire.run({"theme": "light"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: dark は問題なしの ok True を返す
    def test_run_accepts_dark(self):
        result = wire.run({"theme": "dark"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: system は問題なしの ok True を返す
    def test_run_accepts_system(self):
        result = wire.run({"theme": "system"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 大文字違い（Dark）は小文字での指定を促す問題が一件になる
    def test_run_uppercase_gives_lowercase_hint(self):
        result = wire.run({"theme": "Dark"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("小文字", result["problems"][0])

    # 範囲外: 空文字は許可されない問題が一件になる（例外にはしない）
    def test_run_empty_string_is_problem_not_error(self):
        result = wire.run({"theme": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 未知の値は許可されない問題が一件になる
    def test_run_unknown_value_is_problem(self):
        result = wire.run({"theme": "blue"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 前後に空白があるものは完全一致しないので問題になる
    def test_run_whitespace_padded_is_problem(self):
        result = wire.run({"theme": " dark "})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 必須キー（theme）が無い時は ValueError にする
    def test_run_missing_theme_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "dark"})

    # 省略: params を省略すると空の dict とみなされ、theme が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（None・数値・bool・list）は ValueError にする
    def test_run_non_str_theme_raises_value_error(self):
        for bad in (None, 1, True, ["dark"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"theme": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["dark"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda theme: True):
            out = wire.run({"theme": "dark"})
        self.assertEqual(out, {"result": True})

    # 余分なキーは無視され、theme だけが使われる
    def test_run_ignores_extra_keys(self):
        result = wire.run({"theme": "light", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"theme": "Dark", "extra": 2}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_theme_check_op")


if __name__ == "__main__":
    unittest.main()
