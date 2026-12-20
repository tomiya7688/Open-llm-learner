# wire_chat_search_scope_check の試験（unittest）。正常系（all・this_chat・this_folder）、範囲外（未知の文字列・空文字・大文字違い）、必須キー欠落（省略を含む）、型違い（int・None・list・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_search_scope_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["使える範囲の値の時に ok になり problems が空であることを確かめる","範囲外の値の時に ok が False になり problems に一件入ることを確かめる","空文字と大文字違いも範囲外として扱うことを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_search_scope_check as wire

# 範囲外の時に問題として入る文字列（neo 側の宣言と同じ文言）
_PROBLEM = "検索の範囲は all・this_chat・this_folder のいずれかにしてください"


class TestWireChatSearchScopeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 使える範囲の値（all・this_chat・this_folder）は ok になり、problems は空になる
    def test_run_returns_ok_for_each_valid_scope(self):
        for scope in ("all", "this_chat", "this_folder"):
            with self.subTest(scope=scope):
                result = wire.run({"scope": scope})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 使えない文字列は ok が False になり、問題が一件入る
    def test_run_reports_problem_for_unknown_scope(self):
        result = wire.run({"scope": "everything"})
        self.assertEqual(result, {"ok": False, "problems": [_PROBLEM]})

    # 範囲外: 空文字は使える範囲ではないので問題になる
    def test_run_reports_problem_for_empty_scope(self):
        result = wire.run({"scope": ""})
        self.assertEqual(result, {"ok": False, "problems": [_PROBLEM]})

    # 範囲外: 大文字違いは別の値として扱い、問題になる
    def test_run_reports_problem_for_case_mismatch(self):
        result = wire.run({"scope": "ALL"})
        self.assertEqual(result, {"ok": False, "problems": [_PROBLEM]})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（scope）が無い時は ValueError にする
    def test_run_missing_scope_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"range": "all"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (1, 1.5, None, ["all"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"scope": bad})

    # bool は int の部分型だが、str の引数に対して型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"scope": True})
        with self.assertRaises(ValueError):
            wire.run({"scope": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["all"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda scope: True):
            result = wire.run({"scope": "all"})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"scope": "everything"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_search_scope_check_op")


if __name__ == "__main__":
    unittest.main()
