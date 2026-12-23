# wire_yaml_key_check の試験（unittest）。正常系（使えるキー名・使えないキー名）、境界（英字で始まる最短のキー、末尾の改行）、型違い（str 以外の key、bool を含む）、必須キー欠落、省略・非 dict の params、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_yaml_key_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["英字で始まり英数字と「_」だけのキーで ok が True になることを確かめる","使えない形のキーで ok が False と問題の一覧になることを確かめる","1 文字の英字キーが ok になることを確かめる","末尾の改行や全角文字を含むキーが不正になることを確かめる","str 以外の key（int・None・bool・list）が ValueError になることを確かめる","key が無い時に ValueError になることを確かめる","params を省略した時に key が無いので ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","余分なキーは無視されることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_yaml_key_check as wire


class TestWireYamlKeyCheck(unittest.TestCase):
    # {"責務":"run の正常系・不正なキー・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 英字で始まり英数字と「_」だけのキーは ok が True で問題の一覧が空になる
    def test_run_accepts_valid_key(self):
        result = wire.run({"key": "model_name2"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 1 文字の英字だけのキーも ok になる
    def test_run_accepts_single_letter_key(self):
        result = wire.run({"key": "a"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 数字で始まるキーは ok が False で、問題が一件の一覧になる
    def test_run_rejects_leading_digit(self):
        result = wire.run({"key": "1abc"})
        self.assertEqual(result, {"ok": False, "problems": ["キー名が不正"]})

    # 範囲外: 使えない記号・空白・空文字のキーは ok が False になる
    def test_run_rejects_invalid_characters(self):
        for bad in ("a-b", "a b", "", "_abc", "a.b"):
            with self.subTest(bad=bad):
                result = wire.run({"key": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(result["problems"], ["キー名が不正"])

    # 境界: 末尾の改行は全体一致で不正になる
    def test_run_rejects_trailing_newline(self):
        result = wire.run({"key": "abc\n"})
        self.assertFalse(result["ok"])

    # 範囲外: 全角文字や他言語の文字は不正になる
    def test_run_rejects_non_ascii_letters(self):
        for bad in ("ａｂｃ", "あいう", "é"):
            with self.subTest(bad=bad):
                result = wire.run({"key": bad})
                self.assertFalse(result["ok"])

    # 型が違う時（str 以外の key）は ValueError にする（int・None・bool・list）
    def test_run_non_str_key_raises_value_error(self):
        for bad in (1, None, True, ["abc"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"key": bad})

    # 必須キー（key）が無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "abc"})

    # 省略: params を省略すると空の dict とみなされ、key が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["abc"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 余分なキーは無視され、key だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"key": "abc", "extra": 123})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda key: True):
            out = wire.run({"key": "abc"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"key": "1bad"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_yaml_key_check_op")


if __name__ == "__main__":
    unittest.main()
