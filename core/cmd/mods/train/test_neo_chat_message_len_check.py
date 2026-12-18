# neo_chat_message_len_check（U9082）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"発言の長さ検査の正常系、境界、型と範囲のエラーを試験する"}}
import unittest

from neo_chat_message_len_check import neo_chat_message_len_check


class NeoChatMessageLenCheckTest(unittest.TestCase):
    # {"責務":{"NeoChatMessageLenCheckTest":"発言の長さ検査の結果と拒否する入力を試験する"}}

    # 試験名: 上限内の長さは ok になる
    def test_within_limit_is_ok(self):
        self.assertEqual(neo_chat_message_len_check(10, 100), {"ok": True, "problems": []})

    # 試験名: 上限ちょうどは ok、一字超えると問題になる
    def test_boundary_at_limit(self):
        self.assertTrue(neo_chat_message_len_check(100, 100)["ok"])
        result = neo_chat_message_len_check(101, 100)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["発言が長すぎる"])

    # 試験名: 長さ 0 は ok、上限 1 の境界も確かめる
    def test_zero_and_minimum_limit(self):
        self.assertTrue(neo_chat_message_len_check(0, 1)["ok"])
        self.assertFalse(neo_chat_message_len_check(2, 1)["ok"])

    # 試験名: bool や文字列は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_message_len_check(True, 10)
        with self.assertRaises(TypeError):
            neo_chat_message_len_check(5, False)
        with self.assertRaises(TypeError):
            neo_chat_message_len_check("5", 10)

    # 試験名: 負の長さと 0 以下の上限は ValueError
    def test_range_error(self):
        with self.assertRaises(ValueError):
            neo_chat_message_len_check(-1, 10)
        with self.assertRaises(ValueError):
            neo_chat_message_len_check(5, 0)


if __name__ == "__main__":
    unittest.main()
