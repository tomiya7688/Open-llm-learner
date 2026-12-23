# wire_settings_key_check の試験（unittest）。正常系（形式が正しいキー）、形式違い（大文字・数字始まり・記号・空・改行・65 字）、境界（1 字・64 字）、必須キー欠落、型違い（int・bool・None・list）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_settings_key_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["形式が正しいキーで ok が True と問題の一覧が空になることを確かめる","形式が違うキーで ok が False と「キーの形式が違う」の一件になることを確かめる","長さの境界（1 字・64 字・65 字）を確かめる","必須キー（key）が無い時に ValueError になることを確かめる","型が違う時（int・bool・None・list）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_settings_key_check as wire


class TestWireSettingsKeyCheck(unittest.TestCase):
    # {"責務":"run の正常系・形式違い・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 英小文字で始まる正しいキーは ok が True で問題の一覧が空になる
    def test_run_valid_key_is_ok(self):
        result = wire.run({"key": "model_name"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 英小文字・数字・アンダースコアを含むキーも正しい
    def test_run_key_with_digits_and_underscore_is_ok(self):
        result = wire.run({"key": "a1_b2"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 大文字を含むキーは「キーの形式が違う」の一件になる
    def test_run_uppercase_key_is_invalid(self):
        result = wire.run({"key": "Model"})
        self.assertEqual(result, {"ok": False, "problems": ["キーの形式が違う"]})

    # 範囲外: 数字で始まるキーは形式が違う
    def test_run_key_starting_with_digit_is_invalid(self):
        result = wire.run({"key": "1abc"})
        self.assertEqual(result, {"ok": False, "problems": ["キーの形式が違う"]})

    # 範囲外: ハイフンなどの記号を含むキーは形式が違う
    def test_run_key_with_symbol_is_invalid(self):
        for bad in ("a-b", "a.b", "a b"):
            with self.subTest(bad=bad):
                result = wire.run({"key": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(result["problems"], ["キーの形式が違う"])

    # 範囲外: 空文字のキーは形式が違う
    def test_run_empty_key_is_invalid(self):
        result = wire.run({"key": ""})
        self.assertEqual(result, {"ok": False, "problems": ["キーの形式が違う"]})

    # 範囲外: 末尾の改行を含むキーは fullmatch により形式が違う
    def test_run_key_with_trailing_newline_is_invalid(self):
        result = wire.run({"key": "abc\n"})
        self.assertFalse(result["ok"])

    # 境界: 1 字の英小文字は正しい
    def test_run_single_letter_key_is_ok(self):
        result = wire.run({"key": "a"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 64 字のキーは正しく、65 字のキーは形式が違う
    def test_run_key_length_boundary(self):
        self.assertTrue(wire.run({"key": "a" * 64})["ok"])
        self.assertFalse(wire.run({"key": "a" * 65})["ok"])

    # 省略: params を省略すると空の dict とみなされ、key が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（key）が無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "abc"})

    # 型が違う時（key が str でない）は ValueError にする
    def test_run_non_str_key_raises_value_error(self):
        for bad in (1, None, ["abc"], True):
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

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"key": "Bad-Key"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_settings_key_check_op")


if __name__ == "__main__":
    unittest.main()
