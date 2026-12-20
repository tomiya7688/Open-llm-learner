# wire_chat_language_code_check の試験（unittest）。正常系（許可された7言語）、範囲外（未対応コード・空文字・大文字・地域付き）、必須キー欠落、型違い、params の型違い、params が変更されないこと、非 dict 戻り値の包み、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_language_code_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["許可された言語コードで ok になることを確かめる","未対応のコード・空文字・大文字・地域付きで ok が False になり problems に一件入ることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","run が params を変更しないことを確かめる","非 dict の戻り値が {\"result\": 値} に包まれることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_language_code_check as wire


class TestWireChatLanguageCodeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 許可された7言語（ja・en・zh・ko・fr・de・es）は ok になり、problems は空になる
    def test_run_returns_ok_for_allowed_codes(self):
        for code in ("ja", "en", "zh", "ko", "fr", "de", "es"):
            with self.subTest(code=code):
                result = wire.run({"code": code})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 一覧に無いコードは ok が False で、problems に一件入る
    def test_run_reports_problem_for_unsupported_code(self):
        result = wire.run({"code": "xx"})
        self.assertEqual(result["ok"], False)
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("xx", result["problems"][0])

    # 範囲外: 空文字・大文字・地域付き（ja-JP）・前後に空白があるものは一覧に無いので ok が False になる
    def test_run_reports_problem_for_out_of_range_strings(self):
        for bad in ("", "JA", "ja-JP", " ja", "ja "):
            with self.subTest(bad=bad):
                result = wire.run({"code": bad})
                self.assertEqual(result["ok"], False)
                self.assertEqual(len(result["problems"]), 1)

    # 省略: params を省略すると空の dict とみなされ、必須キー（code）が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（code）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、code が無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"lang": "ja"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, 1, b"ja", ["ja"], ("ja",)):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"code": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["code"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"code": "xx"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 戻り値が dict でない時は {"result": 値} に包まれる（呼び出し先を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda code: 5):
            result = wire.run({"code": "ja"})
        self.assertEqual(result, {"result": 5})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_language_code_check_op")


if __name__ == "__main__":
    unittest.main()
