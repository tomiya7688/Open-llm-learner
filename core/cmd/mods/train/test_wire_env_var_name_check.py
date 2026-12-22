# wire_env_var_name_check の試験（unittest）。正常系（正しい名前・不正な名前）、境界（空文字・末尾改行・先頭が数字や「_」）、必須キー欠落、型違い（name が str でない・bool）、params の型違い（list・None）、省略、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_env_var_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正しい名前の時に ok が True で problems が空になることを確かめる","不正な名前の時に ok が False で問題が一件になることを確かめる","空文字・末尾改行・先頭が数字や「_」の名前が不正になることを確かめる","必須キー（name）が無い時に ValueError になることを確かめる","型が違う時（name が str でない・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると name が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_env_var_name_check as wire


class TestWireEnvVarNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 英大文字・数字・「_」だけで英大文字始まりの名前は ok が True で問題が無い
    def test_run_valid_name_is_ok(self):
        result = wire.run({"name": "ABC_1"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 英小文字を含む名前は ok が False で問題が一件になる
    def test_run_lowercase_name_is_invalid(self):
        result = wire.run({"name": "abc"})
        self.assertEqual(result, {"ok": False, "problems": ["環境変数名が不正"]})

    # 境界: 先頭が数字の名前は不正になる
    def test_run_leading_digit_is_invalid(self):
        result = wire.run({"name": "1A"})
        self.assertFalse(result["ok"])

    # 境界: 先頭が「_」の名前は不正になる（先頭は英大文字だけを許す）
    def test_run_leading_underscore_is_invalid(self):
        result = wire.run({"name": "_A"})
        self.assertFalse(result["ok"])

    # 境界: 空文字は先頭の英大文字が無いので不正になる
    def test_run_empty_name_is_invalid(self):
        result = wire.run({"name": ""})
        self.assertFalse(result["ok"])

    # 境界: 末尾に改行があると全体一致しないので不正になる
    def test_run_trailing_newline_is_invalid(self):
        result = wire.run({"name": "A\n"})
        self.assertFalse(result["ok"])

    # 範囲外: 記号や空白を含む名前は不正になる
    def test_run_symbols_and_spaces_are_invalid(self):
        for bad in ("A-B", "A B", "A.B"):
            with self.subTest(bad=bad):
                self.assertFalse(wire.run({"name": bad})["ok"])

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "ABC"})

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, None, ["A"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 型が違う時（name が bool）は str でないので ValueError にする
    def test_run_bool_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"name": True})

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["ABC"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "ABC"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "abc"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_env_var_name_check_op")


if __name__ == "__main__":
    unittest.main()
