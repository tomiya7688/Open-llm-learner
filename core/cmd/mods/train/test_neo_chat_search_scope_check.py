# neo_chat_search_scope_check（U9295）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"検索の範囲の判定、範囲外の値の問題化、型の拒否を試験する"}}
import unittest

from neo_chat_search_scope_check import neo_chat_search_scope_check


class NeoChatSearchScopeCheckTest(unittest.TestCase):
    # {"責務":{"NeoChatSearchScopeCheckTest":"neo_chat_search_scope_check の判定結果と拒否する入力を試験する"}}

    # 試験名: 3 つの範囲はいずれも ok になる
    def test_known_scopes_are_ok(self):
        for scope in ("all", "this_chat", "this_folder"):
            self.assertEqual(neo_chat_search_scope_check(scope), {"ok": True, "problems": []})

    # 試験名: 範囲に無い値は問題として返る
    def test_unknown_scope_is_problem(self):
        for scope in ("other", "", "ALL"):
            result = neo_chat_search_scope_check(scope)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    # 試験名: str 以外は型エラーになる（bool を含む）
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            neo_chat_search_scope_check(None)
        with self.assertRaises(TypeError):
            neo_chat_search_scope_check(True)


if __name__ == "__main__":
    unittest.main()
