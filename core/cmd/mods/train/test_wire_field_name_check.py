# wire_field_name_check の試験（unittest）。正常系（形式に合う・合わない）、境界（先頭文字・長さ 31 と 32 と 33・改行を含む）、空文字、必須キー欠落、型違い（str でない・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_field_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["形式に合う項目名で {\"result\": True} になることを確かめる","形式に合わない項目名で {\"result\": False} になることを確かめる","先頭が数字や末尾が改行の時に False になることを確かめる","長さ 32 は True、33 は False になることを確かめる","空文字は False になることを確かめる","params を省略した時と name が無い時に ValueError になることを確かめる","name が str でない時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_field_name_check as wire


class TestWireFieldNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 英字で始まる単純な項目名は {"result": True} になる
    def test_run_valid_name_returns_true(self):
        result = wire.run({"name": "field_1"})
        self.assertEqual(result, {"result": True})

    # 正常系: _ で始まる項目名も形式に合うので True になる
    def test_run_name_starting_with_underscore_returns_true(self):
        result = wire.run({"name": "_tmp"})
        self.assertEqual(result, {"result": True})

    # 範囲外: 数字で始まる項目名は {"result": False} になる
    def test_run_name_starting_with_digit_returns_false(self):
        result = wire.run({"name": "1abc"})
        self.assertEqual(result, {"result": False})

    # 範囲外: 記号を含む項目名は {"result": False} になる
    def test_run_name_with_symbol_returns_false(self):
        result = wire.run({"name": "a-b"})
        self.assertEqual(result, {"result": False})

    # 境界: 末尾に改行があると全体一致しないので False になる
    def test_run_trailing_newline_returns_false(self):
        result = wire.run({"name": "abc\n"})
        self.assertEqual(result, {"result": False})

    # 境界: 長さ 32（先頭 1 字と後続 31 字）は True、長さ 33 は False になる
    def test_run_length_boundary(self):
        ok_name = "a" * 32
        ng_name = "a" * 33
        self.assertEqual(wire.run({"name": ok_name}), {"result": True})
        self.assertEqual(wire.run({"name": ng_name}), {"result": False})

    # 境界: 空文字は形式に合わないので False になる
    def test_run_empty_name_returns_false(self):
        result = wire.run({"name": ""})
        self.assertEqual(result, {"result": False})

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "abc"})

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, None, ["a"], 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 型が違う時（bool）は str ではないので ValueError にする
    def test_run_bool_name_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["abc"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の代わりに差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: "ok"):
            out = wire.run({"name": "abc"})
        self.assertEqual(out, {"result": "ok"})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "field_1", "extra": [1, 2]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_field_name_check_op")


if __name__ == "__main__":
    unittest.main()
