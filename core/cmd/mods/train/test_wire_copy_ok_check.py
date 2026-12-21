# wire_copy_ok_check の試験（unittest）。正常系・範囲外（空文字列、空白だけ）、必須キー欠落、型違い（int・None・list・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_copy_ok_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["内容のある文字列で ok が True になることを確かめる","空文字列で ok が False になり problems に一件入ることを確かめる","空白だけの文字列は内容ありとして ok になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","キー名が違う時に ValueError になることを確かめる","型が違う時（int・None・list・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_copy_ok_check as wire


class TestWireCopyOkCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 内容のある文字列は ok になり、problems は空になる
    def test_run_returns_ok_for_text(self):
        result = wire.run({"text": "abc"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 日本語の文字列も内容ありとして ok になる
    def test_run_returns_ok_for_japanese_text(self):
        result = wire.run({"text": "コピーする文章"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空文字列は ok が False になり、「コピーする内容がない」が一件入る
    def test_run_reports_problem_for_empty_text(self):
        result = wire.run({"text": ""})
        self.assertEqual(result, {"ok": False, "problems": ["コピーする内容がない"]})

    # 境界: 空白だけの文字列は仕様どおり内容ありとして ok になる
    def test_run_accepts_whitespace_only_text(self):
        result = wire.run({"text": "   "})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（text）が無い時は ValueError にする
    def test_run_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"string": "abc"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (10, 1.5, None, ["a"], b"abc"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": bad})

    # bool は int の部分型だが、str の引数としても型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"text": True})
        with self.assertRaises(ValueError):
            wire.run({"text": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["abc"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # params が文字列の時も dict ではないので TypeError にする
    def test_run_str_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run("abc")

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda text: True):
            result = wire.run({"text": "abc"})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"text": ""}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_copy_ok_check_op")


if __name__ == "__main__":
    unittest.main()
