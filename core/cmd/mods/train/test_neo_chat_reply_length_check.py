# 判断: 純粋関数の試験。副作用なし。
import unittest

from neo_chat_reply_length_check import neo_chat_reply_length_check


class NeoChatReplyLengthCheckTest(unittest.TestCase):
    # 試験: 許可された値は ok
    def test_valid(self):
        for good in ("short", "normal", "long"):
            self.assertEqual(neo_chat_reply_length_check(good), {"ok": True, "problems": []})

    # 試験: 許可されない str は problems に入る
    def test_invalid_goes_to_problems(self):
        result = neo_chat_reply_length_check("medium")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 試験: str 以外は TypeError
    def test_type_error(self):
        for bad in (None, 1, True, ["long"]):
            with self.assertRaises(TypeError):
                neo_chat_reply_length_check(bad)


if __name__ == "__main__":
    unittest.main()
