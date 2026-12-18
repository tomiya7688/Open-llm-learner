import unittest

from neo_chat_title_text_u8753 import neo_chat_title_text_u8753


class NeoChatTitleTextU8753Test(unittest.TestCase):
    # 正常系: 前後の空白を除き、30 文字以下はそのまま返す

    def test_trims_and_keeps_short_title(self):
        self.assertEqual(neo_chat_title_text_u8753("  今日の予定  "), "今日の予定")

    def test_keeps_title_of_exactly_30_chars(self):
        title = "あ" * 30
        self.assertEqual(neo_chat_title_text_u8753(title), title)

    # 境界系: 31 文字以上は 29 文字＋「…」にする

    def test_cuts_title_over_30_chars(self):
        title = "い" * 31
        self.assertEqual(neo_chat_title_text_u8753(title), "い" * 29 + "…")

    # 空: 既定の名前にする

    def test_empty_or_blank_becomes_untitled(self):
        self.assertEqual(neo_chat_title_text_u8753(""), "無題の会話")
        self.assertEqual(neo_chat_title_text_u8753(" \t "), "無題の会話")

    # 拒否系: 型違いは TypeError

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            neo_chat_title_text_u8753(None)


if __name__ == "__main__":
    unittest.main()
