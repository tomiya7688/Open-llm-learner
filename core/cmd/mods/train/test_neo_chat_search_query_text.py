# neo_chat_search_query_text（U9293）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"検索語の表示文の整形、空白だけの拒否、型の拒否を試験する"}}
import unittest

from neo_chat_search_query_text import neo_chat_search_query_text


class NeoChatSearchQueryTextTest(unittest.TestCase):
    # {"責務":{"NeoChatSearchQueryTextTest":"neo_chat_search_query_text の表示文と拒否する入力を試験する"}}

    # 試験名: 前後の空白を取って「検索: 語」にする
    def test_formats_trimmed_query(self):
        self.assertEqual(neo_chat_search_query_text("  猫  "), "検索: 猫")

    # 試験名: 空白だけと空は値エラーになる
    def test_blank_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_search_query_text("")
        with self.assertRaises(ValueError):
            neo_chat_search_query_text(" \t ")

    # 試験名: str 以外は型エラーになる（bool を含む）
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            neo_chat_search_query_text(None)
        with self.assertRaises(TypeError):
            neo_chat_search_query_text(False)


if __name__ == "__main__":
    unittest.main()
