# wire_crlf_check の試験（unittest）。正常系（CRLF なし・CRLF あり）、境界（単独の CR・LF・空文字・複数の CRLF）、必須キー欠落、型違い（text が str でない・bool）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、余分なキーの無視、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_crlf_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["CRLF を含まない文字列で ok が True になることを確かめる","CRLF を含む文字列で ok が False と CRLF の問題になることを確かめる","単独の CR や単独の LF は問題にならないことを確かめる","空文字と複数の CRLF を確かめる","必須キー（text）が無い時に ValueError になることを確かめる","text が str でない時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","余分なキーが無視されることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_crlf_check as wire


class TestWireCrlfCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: CRLF を含まない文字列は ok が True で problems が空になる
    def test_run_ok_when_no_crlf(self):
        result = wire.run({"text": "abc\ndef"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: CRLF を含む文字列は ok が False で「CRLF を含む」の問題が一件になる
    def test_run_detects_crlf(self):
        result = wire.run({"text": "abc\r\ndef"})
        self.assertEqual(result, {"ok": False, "problems": ["CRLF を含む"]})

    # 境界: 単独の LF は問題にならない
    def test_run_lone_lf_is_ok(self):
        result = wire.run({"text": "a\nb\nc"})
        self.assertTrue(result["ok"])

    # 境界: 単独の CR は問題にならない
    def test_run_lone_cr_is_ok(self):
        result = wire.run({"text": "a\rb"})
        self.assertTrue(result["ok"])

    # 境界: 空文字は問題なしになる
    def test_run_empty_text_is_ok(self):
        result = wire.run({"text": ""})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: CRLF が複数あっても問題は一件にまとめられる
    def test_run_multiple_crlf_gives_single_problem(self):
        result = wire.run({"text": "a\r\nb\r\nc\r\n"})
        self.assertEqual(result, {"ok": False, "problems": ["CRLF を含む"]})

    # 省略: params を省略すると空の dict とみなされ、text が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（text）が無い時は ValueError にする
    def test_run_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "a\r\nb"})

    # 型が違う時（text が str でない）は ValueError にする
    def test_run_non_str_text_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"], b"a\r\nb"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": bad})

    # 型が違う時（bool）は str の型違いとして ValueError にする
    def test_run_bool_text_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["a\r\nb"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（対象関数を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda text: True):
            out = wire.run({"text": "abc"})
        self.assertEqual(out, {"result": True})

    # 余分なキーは無視され、text だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"text": "abc", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"text": "a\r\nb", "extra": 1}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_crlf_check_op")


if __name__ == "__main__":
    unittest.main()
