# wire_url_scheme_check の試験（unittest）。正常系（http・https）、大文字小文字、範囲外（http/https 以外）、省略時の既定、必須キー欠落、型違い（str 以外・bool）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_url_scheme_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["http:// で始まる URL が ok になることを確かめる","https:// で始まる URL が ok になることを確かめる","大文字で書いた scheme も ok になることを確かめる","http・https 以外の scheme が ok False と一件の問題になることを確かめる","params を省略すると url が無いので ValueError になることを確かめる","url キーが無い時に ValueError になることを確かめる","url が str 以外（bool を含む）の時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_url_scheme_check as wire


class TestWireUrlSchemeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: http:// で始まる URL は ok が True で問題が空になる
    def test_run_accepts_http(self):
        result = wire.run({"url": "http://example.com"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: https:// で始まる URL は ok が True で問題が空になる
    def test_run_accepts_https(self):
        result = wire.run({"url": "https://example.com/path"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 大文字で書いた scheme も小文字に直して比べるので ok になる
    def test_run_accepts_uppercase_scheme(self):
        result = wire.run({"url": "HTTPS://EXAMPLE.COM"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: ftp の scheme は ok が False で、問題が一件だけになる
    def test_run_rejects_ftp_scheme(self):
        result = wire.run({"url": "ftp://example.com"})
        self.assertEqual(result, {"ok": False, "problems": ["http か https のみ"]})

    # 範囲外: scheme が無い文字列は ok が False になる
    def test_run_rejects_missing_scheme(self):
        result = wire.run({"url": "example.com"})
        self.assertEqual(result["ok"], False)
        self.assertEqual(len(result["problems"]), 1)

    # 境界: 空文字は http にも https にも一致しないので ok が False になる
    def test_run_rejects_empty_string(self):
        result = wire.run({"url": ""})
        self.assertEqual(result["ok"], False)

    # 省略: params を省略すると空の dict とみなされ、url が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（url）が無い時は ValueError にする
    def test_run_missing_url_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "https://example.com"})

    # 型違い: url が str でない時（bool を含む）は ValueError にする
    def test_run_non_str_url_raises_value_error(self):
        for bad in (True, False, 1, None, ["https://example.com"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"url": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["https://example.com"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda url: True):
            out = wire.run({"url": "https://example.com"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"url": "ftp://example.com"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_url_scheme_check_op")


if __name__ == "__main__":
    unittest.main()
