# neo_chat_search_query_check（U9292）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"検索語の空白判定、200 文字の上限、型の拒否を試験する"}}
import unittest

from neo_chat_search_query_check import neo_chat_search_query_check


class NeoChatSearchQueryCheckTest(unittest.TestCase):
    # {"責務":{"NeoChatSearchQueryCheckTest":"neo_chat_search_query_check の判定結果と拒否する入力を試験する"}}

    # 試験名: 通常の検索語は ok になる
    def test_normal_query_is_ok(self):
        self.assertEqual(neo_chat_search_query_check("猫"), {"ok": True, "problems": []})

    # 試験名: 200 文字ちょうどは ok、201 文字は問題になる
    def test_length_boundary(self):
        self.assertTrue(neo_chat_search_query_check("a" * 200)["ok"])
        result = neo_chat_search_query_check("a" * 201)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 試験名: 空と空白だけは問題になる
    def test_blank_query_is_problem(self):
        for query in ("", "   ", "\t"):
            result = neo_chat_search_query_check(query)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    # 試験名: str 以外は型エラーになる（bool を含む）
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            neo_chat_search_query_check(None)
        with self.assertRaises(TypeError):
            neo_chat_search_query_check(True)


if __name__ == "__main__":
    unittest.main()
