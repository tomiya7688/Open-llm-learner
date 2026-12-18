# neo_chat_search_scope_label（U9294）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"検索の範囲の表示名への変換、範囲外の値と型の拒否を試験する"}}
import unittest

from neo_chat_search_scope_label import neo_chat_search_scope_label


class NeoChatSearchScopeLabelTest(unittest.TestCase):
    # {"責務":{"NeoChatSearchScopeLabelTest":"neo_chat_search_scope_label の表示名と拒否する入力を試験する"}}

    # 試験名: 3 つの範囲がそれぞれの表示名になる
    def test_known_scopes(self):
        self.assertEqual(neo_chat_search_scope_label("all"), "すべての会話")
        self.assertEqual(neo_chat_search_scope_label("this_chat"), "この会話")
        self.assertEqual(neo_chat_search_scope_label("this_folder"), "このフォルダ")

    # 試験名: 範囲に無い値は値エラーになる
    def test_unknown_scope_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_search_scope_label("other")
        with self.assertRaises(ValueError):
            neo_chat_search_scope_label("")

    # 試験名: str 以外は型エラーになる（bool を含む）
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            neo_chat_search_scope_label(None)
        with self.assertRaises(TypeError):
            neo_chat_search_scope_label(True)


if __name__ == "__main__":
    unittest.main()
