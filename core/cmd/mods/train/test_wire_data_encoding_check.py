# wire_data_encoding_check の試験（unittest）。対応済みの文字コード（utf-8・utf-8-sig）、未対応・境界（空文字・大文字）、必須キー欠落、型違い（str 以外・bool）、params の型違い（list・None）、省略、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_encoding_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["対応済みの utf-8 と utf-8-sig が ok になることを確かめる","未対応の文字コードが ok になり問題が一件になることを確かめる","空文字と大文字の表記が未対応になることを確かめる","必須キー（encoding）が無い時に ValueError になることを確かめる","型が違う時（str 以外・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると encoding が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_encoding_check as wire


class TestWireDataEncodingCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: utf-8 は対応済みなので ok が True で problems が空の dict を返す（包まない）
    def test_run_utf8_is_ok(self):
        result = wire.run({"encoding": "utf-8"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: utf-8-sig も対応済みなので ok が True になる
    def test_run_utf8_sig_is_ok(self):
        result = wire.run({"encoding": "utf-8-sig"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 未対応の文字コードは ok が False で問題が一件になる
    def test_run_unsupported_encoding_lists_one_problem(self):
        result = wire.run({"encoding": "shift_jis"})
        self.assertEqual(result, {"ok": False, "problems": ["文字コードが未対応"]})

    # 境界: 空文字は未対応として ok が False になる
    def test_run_empty_string_is_unsupported(self):
        result = wire.run({"encoding": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["文字コードが未対応"])

    # 境界: 大文字の表記（UTF-8）は対応一覧と完全一致しないため未対応になる
    def test_run_uppercase_encoding_is_unsupported(self):
        result = wire.run({"encoding": "UTF-8"})
        self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、encoding が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（encoding）が無い時は ValueError にする
    def test_run_missing_encoding_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "utf-8"})

    # 型が違う時（str 以外）は ValueError にする
    def test_run_non_str_encoding_raises_value_error(self):
        for bad in (1, 1.5, None, b"utf-8", ["utf-8"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"encoding": bad})

    # 型が違う時（bool）は str ではないので ValueError にする
    def test_run_bool_encoding_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"encoding": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["utf-8"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda encoding: True):
            out = wire.run({"encoding": "utf-8"})
        self.assertEqual(out, {"result": True})

    # 範囲外のキーは無視され、encoding だけで判定される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"encoding": "utf-8", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"encoding": "shift_jis"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_encoding_check_op")


if __name__ == "__main__":
    unittest.main()
