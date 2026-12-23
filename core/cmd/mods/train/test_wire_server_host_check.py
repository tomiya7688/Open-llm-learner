# wire_server_host_check の試験（unittest）。対応する宛先（local・localhost・0.0.0.0）、未対応の宛先、大文字小文字の違い、空文字、必須キー欠落、型違い（host が str でない・bool）、params の型違い（list・None・省略）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_server_host_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["対応する宛先が ok になり problems が空であることを確かめる","未対応の宛先が ok False と「宛先が未対応」の problems になることを確かめる","大文字小文字の違いや空文字も未対応として扱うことを確かめる","必須キー（host）が無い時に ValueError になることを確かめる","型が違う時（host が str でない、bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略した時に host が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_server_host_check as wire


class TestWireServerHostCheck(unittest.TestCase):
    # {"責務":"run の正常系・未対応・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: local は対応する宛先なので ok が True、problems は空になる
    def test_run_local_is_ok(self):
        result = wire.run({"host": "local"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: localhost は対応する宛先なので ok が True になる
    def test_run_localhost_is_ok(self):
        result = wire.run({"host": "localhost"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 0.0.0.0 は対応する宛先なので ok が True になる
    def test_run_any_address_is_ok(self):
        result = wire.run({"host": "0.0.0.0"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 対応しない宛先は ok が False になり、「宛先が未対応」の一件になる
    def test_run_unsupported_host_is_not_ok(self):
        result = wire.run({"host": "example.com"})
        self.assertEqual(result, {"ok": False, "problems": ["宛先が未対応"]})

    # 境界: 大文字の LOCALHOST は完全一致しないので未対応になる
    def test_run_host_match_is_case_sensitive(self):
        result = wire.run({"host": "LOCALHOST"})
        self.assertFalse(result["ok"])

    # 境界: 空文字の宛先は未対応として ok が False になる
    def test_run_empty_string_host_is_not_ok(self):
        result = wire.run({"host": ""})
        self.assertEqual(result, {"ok": False, "problems": ["宛先が未対応"]})

    # 境界: 前後に空白があるものは完全一致しないので未対応になる
    def test_run_host_with_spaces_is_not_ok(self):
        result = wire.run({"host": " local "})
        self.assertFalse(result["ok"])

    # 必須キー（host）が無い時は ValueError にする
    def test_run_missing_host_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "local"})

    # 型が違う時（host が str でない）は ValueError にする
    def test_run_non_str_host_raises_value_error(self):
        for bad in (1, 1.5, None, ["local"], ("local",)):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"host": bad})

    # 型が違う時（host が bool）は str の型違いとして ValueError にする
    def test_run_bool_host_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"host": bad})

    # params が省略されると空の dict とみなされ、host が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["local"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda host: True):
            out = wire.run({"host": "local"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"host": "example.com"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_server_host_check_op")


if __name__ == "__main__":
    unittest.main()
