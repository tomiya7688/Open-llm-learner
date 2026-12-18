# 判断: 純粋関数の試験。副作用なし。
import unittest

from neo_chat_reply_length_label import neo_chat_reply_length_label


class NeoChatReplyLengthLabelTest(unittest.TestCase):
    # 試験: 3 つの値が表示名に変わる
    def test_labels(self):
        self.assertEqual(neo_chat_reply_length_label("short"), "短い")
        self.assertEqual(neo_chat_reply_length_label("normal"), "標準")
        self.assertEqual(neo_chat_reply_length_label("long"), "長い")

    # 試験: str 以外は TypeError
    def test_type_error(self):
        for bad in (None, 1, b"short", ["short"]):
            with self.assertRaises(TypeError):
                neo_chat_reply_length_label(bad)

    # 試験: 範囲外の str は ValueError
    def test_value_error(self):
        for bad in ("", "Short", "medium"):
            with self.assertRaises(ValueError):
                neo_chat_reply_length_label(bad)


if __name__ == "__main__":
    unittest.main()
