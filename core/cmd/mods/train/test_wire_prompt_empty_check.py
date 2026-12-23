# wire_prompt_empty_check の試験（unittest）。正常系（本文あり・前後の空白除去）、空入力（空・空白のみ・改行とタブ・全角空白）、必須キー欠落、型違い（text が str でない・None）、params の型違い（list・None）、省略時の挙動、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_prompt_empty_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["本文がある時に前後の空白を除いた text と ok True が返ることを確かめる","空や空白だけの入力が ok False と問題文になることを確かめる","必須キー（text）が無い時に ValueError になることを確かめる","型が違う時（text が str でない、None を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると text の欠落として ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_prompt_empty_check as wire


class TestWirePromptEmptyCheck(unittest.TestCase):
    # {"責務":"run の正常系・空入力・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 本文がある時は ok True で、本文をそのまま text に返す
    def test_run_returns_ok_for_plain_text(self):
        result = wire.run({"text": "こんにちは"})
        self.assertEqual(result, {"ok": True, "problems": [], "text": "こんにちは"})

    # 正常系: 前後の空白は除き、文の途中の空白は残す
    def test_run_strips_only_outer_whitespace(self):
        result = wire.run({"text": "  a b\tc  "})
        self.assertEqual(result["text"], "a b\tc")
        self.assertTrue(result["ok"])

    # 空入力: 空文字は ok False と問題文 1 件になり、text は空文字になる
    def test_run_empty_string_is_not_ok(self):
        result = wire.run({"text": ""})
        self.assertEqual(
            result,
            {"ok": False, "problems": ["入力が空です"], "text": ""},
        )

    # 空入力: 空白・改行・タブ・全角空白だけの入力も空とみなす
    def test_run_whitespace_only_is_not_ok(self):
        for bad in (" ", "\n", "\t", " \n\t ", "\u3000\u3000"):
            with self.subTest(bad=bad):
                result = wire.run({"text": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(result["text"], "")

    # 境界: 本文の前後に改行があっても本文だけが残る
    def test_run_keeps_inner_newlines(self):
        result = wire.run({"text": "\n一行目\n二行目\n"})
        self.assertEqual(result, {"ok": True, "problems": [], "text": "一行目\n二行目"})

    # 必須キー（text）が無い時は ValueError にする
    def test_run_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "x"})

    # 省略: params を省略すると空の dict とみなされ、text が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（text が str でない）は ValueError にする
    def test_run_non_str_text_raises_value_error(self):
        for bad in (1, 1.5, ["a"], b"bytes"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": bad})

    # 型が違う時（None）は入力漏れを見逃さないよう ValueError にする
    def test_run_none_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"text": None})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["text"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda text: True):
            out = wire.run({"text": "a"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"text": "  本文  "}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_prompt_empty_check_op")


if __name__ == "__main__":
    unittest.main()
