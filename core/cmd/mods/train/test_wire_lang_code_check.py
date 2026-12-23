# wire_lang_code_check の試験（unittest）。対応する言語コード（5種）、未対応・大文字・空白・空文字、必須キー欠落（省略と空の dict）、型違い（None・整数・list・bool）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、余分なキーの無視、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_lang_code_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["対応する言語コードが ok True と空の problems になることを確かめる","未対応の言語コードが ok False と問題一覧になることを確かめる","大文字・前後の空白・空文字が未対応になることを確かめる","params の省略と空の dict で、必須キー lang の欠落による ValueError になることを確かめる","lang の型が違う時（None・整数・list・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","余分なキーが無視されることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_lang_code_check as wire


class TestWireLangCodeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 対応する言語コードは ok True で問題の一覧が空になる
    def test_run_supported_lang_is_ok(self):
        result = wire.run({"lang": "ja"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 対応する 5 種の言語コードを順に確かめる
    def test_run_all_supported_langs(self):
        for lang in ("ja", "en", "zh", "ko", "other"):
            with self.subTest(lang=lang):
                result = wire.run({"lang": lang})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 対応していない言語コードは ok False と「未対応の言語」の一覧になる
    def test_run_unsupported_lang_reports_problem(self):
        result = wire.run({"lang": "fr"})
        self.assertEqual(result, {"ok": False, "problems": ["未対応の言語"]})

    # 境界: 大文字は完全一致で照合するため未対応になる
    def test_run_uppercase_lang_is_unsupported(self):
        result = wire.run({"lang": "JA"})
        self.assertFalse(result["ok"])

    # 境界: 前後に空白があるものは未対応になる
    def test_run_lang_with_spaces_is_unsupported(self):
        for lang in (" ja", "ja ", " en "):
            with self.subTest(lang=lang):
                self.assertFalse(wire.run({"lang": lang})["ok"])

    # 境界: 空文字は未対応になる
    def test_run_empty_lang_is_unsupported(self):
        result = wire.run({"lang": ""})
        self.assertEqual(result, {"ok": False, "problems": ["未対応の言語"]})

    # 省略: params を省略すると空の dict とみなされ、lang が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（lang）が無い時は ValueError にする
    def test_run_missing_lang_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "ja"})

    # 型が違う時（lang が str でない）は ValueError にする
    def test_run_non_str_lang_raises_value_error(self):
        for bad in (None, 1, ["ja"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"lang": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["ja"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda lang: ["未対応の言語"]):
            out = wire.run({"lang": "fr"})
        self.assertEqual(out, {"result": ["未対応の言語"]})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"lang": "fr"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 境界: 関数が使わない余分なキーは無視される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"lang": "en", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_lang_code_check_op")


if __name__ == "__main__":
    unittest.main()
