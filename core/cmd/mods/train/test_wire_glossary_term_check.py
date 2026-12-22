# wire_glossary_term_check の試験（unittest）。正常系（用語が正しい・空白だけ・31字以上）、境界（30字ちょうど）、必須キー欠落、型違い（str 以外）、params の型違い（list・None）、省略、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_glossary_term_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正しい用語で ok が True になることを確かめる","空白だけの用語で problems が付くことを確かめる","31 字の用語は不正、30 字ちょうどは正しいことを確かめる","term が無い時に ValueError になることを確かめる","term が str 以外の時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略した時は term が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_glossary_term_check as wire


class TestWireGlossaryTermCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 空でなく 30 字以下の用語は ok が True で problems が空になる
    def test_run_accepts_valid_term(self):
        result = wire.run({"term": "用語"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空白だけの用語は不正として「用語が不正」を返す
    def test_run_rejects_blank_term(self):
        result = wire.run({"term": "   "})
        self.assertEqual(result, {"ok": False, "problems": ["用語が不正"]})

    # 空文字も空として不正にする
    def test_run_rejects_empty_string(self):
        result = wire.run({"term": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["用語が不正"])

    # 境界: 30 字ちょうどの用語は正しい
    def test_run_accepts_exactly_30_chars(self):
        result = wire.run({"term": "あ" * 30})
        self.assertTrue(result["ok"])

    # 範囲外: 31 字の用語は不正にする
    def test_run_rejects_31_chars(self):
        result = wire.run({"term": "あ" * 31})
        self.assertEqual(result, {"ok": False, "problems": ["用語が不正"]})

    # 必須キー（term）が無い時は ValueError にする
    def test_run_missing_term_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "用語"})

    # 省略: params を省略すると空の dict とみなされ、term が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型違い: term が str でない時は ValueError にする（neo 側の TypeError ではなく）
    def test_run_non_str_term_raises_value_error(self):
        for bad in (1, 1.5, None, ["用語"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"term": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["用語"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda term: True):
            out = wire.run({"term": "用語"})
        self.assertEqual(out, {"result": True})

    # 戻り値が dict の時は包まずにそのまま返す
    def test_run_returns_dict_result_unwrapped(self):
        with mock.patch.object(wire, "_TARGET", lambda term: {"ok": True, "problems": []}):
            out = wire.run({"term": "用語"})
        self.assertEqual(out, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"term": "   "}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーがあっても無視して term だけを使う
    def test_run_ignores_extra_keys(self):
        result = wire.run({"term": "用語", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_glossary_term_check_op")


if __name__ == "__main__":
    unittest.main()
